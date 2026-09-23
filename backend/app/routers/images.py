import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image as PILImage
from PIL import UnidentifiedImageError
from sqlalchemy.orm import Session

from app.auth import get_optional_user
from app.config import settings
from app.database import get_db
from app.models import Image, User
from app.schemas import ImageOut

router = APIRouter(prefix="/images", tags=["images"])

MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post("", response_model=ImageOut)
def upload_image(
    file: UploadFile,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
) -> Image:
    suffix = Path(file.filename or "").suffix
    stored_name = f"{uuid.uuid4().hex}{suffix}"
    storage_dir = Path(settings.storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)
    dest_path = storage_dir / stored_name

    contents = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (20 MB max)")
    with dest_path.open("wb") as out:
        out.write(contents)

    try:
        with PILImage.open(dest_path) as img:
            img.verify()
        with PILImage.open(dest_path) as img:
            width, height = img.size
            channels = len(img.getbands())
    except (UnidentifiedImageError, OSError) as exc:
        dest_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid image") from exc

    image = Image(
        filename=file.filename or stored_name,
        storage_path=str(dest_path),
        width=width,
        height=height,
        channels=channels,
        user_id=current_user.id if current_user else None,
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


@router.get("/samples", response_model=list[ImageOut])
def list_samples(db: Session = Depends(get_db)) -> list[Image]:
    return db.query(Image).filter(Image.is_sample.is_(True)).all()


@router.get("/{image_id}", response_model=ImageOut)
def get_image(image_id: int, db: Session = Depends(get_db)) -> Image:
    # Deliberately unauthenticated: an anonymous visitor needs to see their
    # own just-created upload before any login exists. This means privacy
    # here is "omitted from GET /experiments' list", not access control --
    # anyone with a valid id can fetch its detail. See the accounts plan.
    image = db.get(Image, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")
    return image


@router.get("/{image_id}/file")
def get_image_file(image_id: int, db: Session = Depends(get_db)) -> FileResponse:
    image = db.get(Image, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")
    path = Path(image.storage_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Image file not found on disk")
    return FileResponse(path)
