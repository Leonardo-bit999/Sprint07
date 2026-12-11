from typing import Literal

from pydantic import BaseModel, Field, field_validator


class TicketCreate(BaseModel):
    session_id: str | None = Field(default=None, min_length=1, max_length=100)

    solicitante: str = Field(min_length=2, max_length=120)
    sistema: str = Field(min_length=2, max_length=120)
    descricao: str = Field(min_length=10, max_length=2000)

    impacto: Literal["baixo", "medio", "médio", "alto", "critico", "crítico"]

    @field_validator("solicitante", "sistema", "descricao")
    @classmethod
    def clean_text(cls, value):
        cleaned = value.strip()

        if not cleaned:
            raise ValueError("O campo não pode ficar vazio.")

        return cleaned

    @field_validator("impacto")
    @classmethod
    def normalize_impact(cls, value):
        value = value.strip().lower()

        # Padroniza palavras com acento
        return {"médio": "medio", "crítico": "critico"}.get(value, value)


class NotificationResponse(BaseModel):
    id: int
    destinatario: str
    canal: str
    status: str
    mensagem: str


class TicketResponse(BaseModel):
    id: int
    protocolo: str
    session_id: str | None = None
    solicitante: str
    sistema: str
    descricao: str
    impacto: str
    prioridade: str
    status: str
    criado_em: str
    notificacao: NotificationResponse | None = None


class TicketListResponse(BaseModel):
    count: int
    tickets: list[TicketResponse]
