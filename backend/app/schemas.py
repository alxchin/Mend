import datetime

from pydantic import BaseModel, ConfigDict


class ImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    uploaded_at: datetime.datetime
    width: int
    height: int
    channels: int
    is_sample: bool
    source_attribution: str | None = None
