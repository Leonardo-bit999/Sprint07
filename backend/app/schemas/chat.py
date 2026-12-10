
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """
    Estrutura dos dados recebidos para iniciar uma interação.
    """

    question: str = Field(
        min_length=1,
        max_length=1000,
        description="Pergunta enviada pelo colaborador."
    )

    session_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Identificador opcional da sessão."
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("A pergunta não pode conter apenas espaços.")

        return cleaned_value


class ChatResponse(BaseModel):
    """
    Estrutura da resposta devolvida pela API.
    """

    status: str
    message: str
    question: str
    session_id: str | None = None
