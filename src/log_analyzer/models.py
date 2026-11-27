from datetime import datetime

from pydantic import BaseModel


class NetworkLog(BaseModel):
    timestamp: datetime
    hostname: str
    facility: str
    severity: int
    mnemonic: str
    message: str
class LogIngestionError(BaseModel):
    line_number: int
    raw_line: str
    error: str


class IngestionResult(BaseModel):
    total_lines: int
    logs: list[NetworkLog]
    errors: list[LogIngestionError]