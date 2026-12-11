from pydantic import BaseModel, Field


class HistoryItem(BaseModel):
    id: int
    session_id: str | None = None
    question: str
    answer: str
    sources: list[dict[str, str]] = Field(default_factory=list)
    status: str
    created_at: str


class HistoryResponse(BaseModel):
    count: int
    interactions: list[HistoryItem]
