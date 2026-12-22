from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime

class AskRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    question: str = Field(
        min_length=1,
        max_length=1000,
        description="Natural language network investigation question",
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        strict=True,
        description="Maximum number of network logs to retrieve",
    )

class SourceLogResponse(BaseModel):

    timestamp: datetime
    hostname: str
    facility: str

    severity: int = Field(
        ge=0,
        le=7,
        description="Syslog severity level",
    )

    mnemonic: str
    message: str

    score: float = Field(
        allow_inf_nan=False,
        description="Vector similarity score",
    )

class AskResponse(BaseModel):

    answer: str = Field(
        min_length=1,
        description="Evidence-based generated answer",
    )

    sources: list[SourceLogResponse] = Field(
        description="Supporting network log evidence",
    )