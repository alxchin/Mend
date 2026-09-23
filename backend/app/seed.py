import io

from PIL import Image as PILImage
from skimage import data as skdata
from sqlalchemy.orm import Session

from app import storage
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

    for filename, loader, attribution in SAMPLE_SPECS:
        pil_image = PILImage.fromarray(loader())
        buffer = io.BytesIO()
        pil_image.save(buffer, format="PNG")
        location = storage.save_named(f"sample-{filename}", buffer.getvalue())

        db.add(
            Image(
                filename=filename,
                storage_path=location,
                width=pil_image.width,
                height=pil_image.height,
                channels=len(pil_image.getbands()),
                is_sample=True,
                source_attribution=attribution,
            )
        )
    db.commit()
