from pathlib import Path

from PIL import Image as PILImage
from skimage import data as skdata
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Image

# All five are bundled directly with scikit-image (no network fetch at
# startup) and are public-domain / permissively-licensed test images.
# chelsea.png is listed first -- its color/texture makes a synthetic
# blur-then-restore pass dramatically visible, so the frontend uses it
# as the default hero demo image (samples[0]).
SAMPLE_SPECS = [
    ("chelsea.png", skdata.chelsea, "Chelsea the cat, bundled with scikit-image."),
    ("cameraman.png", skdata.camera, "Classic image-processing benchmark image, bundled with scikit-image."),
    ("astronaut.png", skdata.astronaut, "Portrait of astronaut Eileen Collins, bundled with scikit-image."),
    ("coins.png", skdata.coins, "Coins on a flatbed scanner, bundled with scikit-image."),
    (
        "immunohistochemistry.png",
        skdata.immunohistochemistry,
        "Immunohistochemistry-stained tissue micrograph, bundled with scikit-image.",
    ),
]


def seed_sample_images(db: Session) -> None:
    """Idempotently populate a handful of offline, public-domain sample images."""
    already_seeded = db.query(Image).filter(Image.is_sample.is_(True)).first() is not None
    if already_seeded:
        return

    storage_dir = Path(settings.storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)

    for filename, loader, attribution in SAMPLE_SPECS:
        pil_image = PILImage.fromarray(loader())
        dest_path = storage_dir / f"sample-{filename}"
        pil_image.save(dest_path)

        db.add(
            Image(
                filename=filename,
                storage_path=str(dest_path),
                width=pil_image.width,
                height=pil_image.height,
                channels=len(pil_image.getbands()),
                is_sample=True,
                source_attribution=attribution,
            )
        )
    db.commit()
