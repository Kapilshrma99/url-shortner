from datetime import datetime

from pydantic import BaseModel, HttpUrl, field_validator


class URLCreate(BaseModel):
    original_url: HttpUrl
    custom_alias: str | None = None
    expires_at: datetime | None = None
    redirect_type: int = 302
    title: str | None = None

    @field_validator("redirect_type")
    @classmethod
    def validate_redirect_type(cls, value: int) -> int:
        if value not in {301, 302}:
            raise ValueError("redirect_type must be 301 or 302")
        return value


class URLUpdate(BaseModel):
    title: str | None = None
    expires_at: datetime | None = None
    is_active: bool | None = None
    redirect_type: int | None = None


class URLResponse(BaseModel):
    id: int
    short_code: str
    original_url: str
    short_url: str
    title: str | None
    expires_at: datetime | None
    redirect_type: int
    is_active: bool
    click_count: int
    created_at: datetime | None

    class Config:
        from_attributes = True
