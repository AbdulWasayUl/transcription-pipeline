from pydantic import BaseModel


class Segment(BaseModel):
    start: float
    end: float
    text: str


class TranscriptionResponse(BaseModel):
    language: str
    duration_seconds: float
    segment_count: int
    text: str
    segments: list[Segment]
