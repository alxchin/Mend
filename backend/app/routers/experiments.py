import io
import time
from pathlib import Path

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from PIL import Image as PILImage
from sqlalchemy.orm import Session

from app import storage
from app.algorithms import ALGORITHMS, build_params
from app.auth import get_current_user, get_optional_user
from app.database import get_db
from app.limiter import limiter
from app.models import Experiment, ExperimentStep, Image, User
from app.processing.metrics import compute_metrics
from app.schemas import ExperimentOut, ExperimentRunRequest, ExperimentRunResponse

router = APIRouter(prefix="/experiments", tags=["experiments"])


def _load_array(location: str) -> np.ndarray:
    with PILImage.open(io.BytesIO(storage.load_bytes(location))) as img:
        return np.array(img)


@router.post("/run", response_model=ExperimentRunResponse)
@limiter.limit("20/minute")
def run_experiment(
    request: Request,
    payload: ExperimentRunRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
) -> ExperimentRunResponse:
    spec = ALGORITHMS.get(payload.algorithm)
    if spec is None:
        raise HTTPException(status_code=400, detail=f"Unknown algorithm '{payload.algorithm}'")

    image_record = db.get(Image, payload.image_id)
    if image_record is None:
        raise HTTPException(status_code=404, detail="Image not found")

    reference_record = None
    if payload.reference_image_id is not None:
        reference_record = db.get(Image, payload.reference_image_id)
        if reference_record is None:
            raise HTTPException(status_code=404, detail="Reference image not found")

    try:
        params = build_params(spec, payload.params)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        image_array = _load_array(image_record.storage_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Image file not found in storage") from exc

    try:
        start = time.perf_counter()
        result_array = spec.run(image_array, **params)
        elapsed_ms = (time.perf_counter() - start) * 1000
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    psnr = ssim = mse = None
    if reference_record is not None:
        try:
            reference_array = _load_array(reference_record.storage_path)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail="Reference image file not found in storage") from exc
        if reference_array.shape != result_array.shape:
            raise HTTPException(
                status_code=400, detail="Reference image dimensions do not match the result"
            )
        metrics = compute_metrics(result_array, reference_array)
        psnr = metrics["psnr"] if np.isfinite(metrics["psnr"]) else None
        ssim = metrics["ssim"]
        mse = metrics["mse"]

    result_image = PILImage.fromarray(result_array)
    width, height = result_image.size
    channels = len(result_image.getbands())
    buffer = io.BytesIO()
    result_image.save(buffer, format="PNG")
    result_location = storage.save_bytes(buffer.getvalue(), suffix=".png")
    result_filename = Path(result_location).name

    experiment = Experiment(
        image_id=payload.image_id,
        reference_image_id=payload.reference_image_id,
        user_id=current_user.id if current_user else None,
    )
    db.add(experiment)
    db.flush()

    step = ExperimentStep(
        experiment_id=experiment.id,
        order_index=0,
        algorithm_name=payload.algorithm,
        params=params,
        result_storage_path=result_location,
        psnr=psnr,
        ssim=ssim,
        mse=mse,
        processing_time_ms=elapsed_ms,
    )
    db.add(step)

    generated_image_id = None
    generated_reference_image_id = None
    if spec.is_degradation:
        degraded_image = Image(
            filename=result_filename,
            storage_path=result_location,
            width=width,
            height=height,
            channels=channels,
            source_attribution=f"Synthetic degradation of image {payload.image_id}",
            user_id=current_user.id if current_user else None,
        )
        db.add(degraded_image)
        db.flush()
        generated_image_id = degraded_image.id
        generated_reference_image_id = payload.image_id

    db.commit()
    db.refresh(experiment)

    return ExperimentRunResponse(
        experiment=experiment,
        generated_image_id=generated_image_id,
        generated_reference_image_id=generated_reference_image_id,
    )


@router.get("/{experiment_id}", response_model=ExperimentOut)
def get_experiment(experiment_id: int, db: Session = Depends(get_db)) -> Experiment:
    # Deliberately unauthenticated -- see the matching comment on
    # GET /images/{image_id}. Anonymous users need to see their own
    # just-created result; only the list endpoint below is owner-scoped.
    experiment = db.get(Experiment, experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment


@router.get("", response_model=list[ExperimentOut])
def list_experiments(
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Experiment]:
    # Newest-first: offset=0 must return the most RECENT page so "load
    # older" (increasing offset) walks backwards through history, rather
    # than always returning the oldest N regardless of how many exist.
    limit = min(limit, 100)
    return (
        db.query(Experiment)
        .filter(Experiment.user_id == current_user.id)
        .order_by(Experiment.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/{experiment_id}/result")
def get_experiment_result_file(experiment_id: int, download: bool = False, db: Session = Depends(get_db)) -> Response:
    experiment = db.get(Experiment, experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    if not experiment.steps:
        raise HTTPException(status_code=404, detail="Experiment has no steps")
    try:
        data = storage.load_bytes(experiment.steps[0].result_storage_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Result file not found in storage") from exc
    headers = {"Cache-Control": "public, max-age=3600"}
    if download:
        # An attachment header is what makes a cross-origin link download
        # rather than navigate -- browsers ignore <a download> across origins.
        filename = f"mend-{experiment.steps[0].algorithm_name}-{experiment.id}.png"
        headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return Response(content=data, media_type="image/png", headers=headers)
