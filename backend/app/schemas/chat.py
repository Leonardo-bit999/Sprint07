from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1, max_length=1000, description="Pergunta enviada pelo colaborador."
    )

    session_id: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("A pergunta não pode conter apenas espaços.")

        return cleaned_value


class SourceReference(BaseModel):
    documento: str
    categoria: str
    identificador: str


class ChatResponse(BaseModel):
    status: str
    message: str
    question: str
    answer: str
    session_id: str | None = None

    sources: list[SourceReference] = Field(default_factory=list)

    chunks_retrieved: int = 0
