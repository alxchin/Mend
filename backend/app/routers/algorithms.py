from fastapi import APIRouter

from app.algorithms import ALGORITHMS
from app.schemas import AlgorithmOut, ParamSpecOut

router = APIRouter(prefix="/algorithms", tags=["algorithms"])


@router.get("", response_model=list[AlgorithmOut])
def list_algorithms() -> list[AlgorithmOut]:
    return [
        AlgorithmOut(
            name=spec.name,
            label=spec.label,
            description=spec.description,
            params=[ParamSpecOut(**vars(p)) for p in spec.params],
        )
        for spec in ALGORITHMS.values()
    ]
