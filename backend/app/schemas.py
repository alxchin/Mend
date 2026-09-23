import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    email_verified: bool


class SignupRequest(BaseModel):
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    # Both fields are omitted (null) when signup is called with an email
    # that's already registered -- this keeps the response shape identical
    # in outline to a real success so the endpoint can't be scripted into a
    # simple "does this email exist" oracle via a distinct error message.
    token: str | None = None
    user: UserOut | None = None


class VerifyEmailRequest(BaseModel):
    token: str


class RequestPasswordResetRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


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


class ParamSpecOut(BaseModel):
    name: str
    type: str
    default: float | int
    min: float | int
    max: float | int
    step: float | int = 1
    help: str


class AlgorithmOut(BaseModel):
    name: str
    label: str
    description: str
    params: list[ParamSpecOut]


class ExperimentRunRequest(BaseModel):
    image_id: int
    algorithm: str
    params: dict[str, float | int] = Field(default_factory=dict)
    reference_image_id: int | None = None


class ExperimentStepOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_index: int
    algorithm_name: str
    params: dict
    psnr: float | None
    ssim: float | None
    mse: float | None
    processing_time_ms: float | None


class ExperimentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_id: int
    reference_image_id: int | None
    created_at: datetime.datetime
    notes: str | None
    steps: list[ExperimentStepOut]


class ExperimentRunResponse(BaseModel):
    experiment: ExperimentOut
    generated_image_id: int | None = None
    generated_reference_image_id: int | None = None
