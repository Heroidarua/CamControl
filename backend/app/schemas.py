from pydantic import BaseModel, Field, field_validator
from typing import Literal

class CameraCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    protocol: Literal["rtsp"] = "rtsp"
    stream_url: str = Field(min_length=8, max_length=2048)

    @field_validator("stream_url")
    @classmethod
    def validate_rtsp(cls, value: str):
        if not value.lower().startswith(("rtsp://", "rtsps://")):
            raise ValueError("A URL deve começar com rtsp:// ou rtsps://")
        return value
