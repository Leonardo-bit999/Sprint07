
from fastapi import FastAPI

from backend.app.schemas.chat import ChatRequest, ChatResponse


app = FastAPI(
    title="Assistente Inteligente Corporativo",
    description="API para atendimento interno utilizando Inteligência Artificial.",
    version="0.2.0"
)


@app.get("/", tags=["Início"])
async def home():
    return {
        "message": "Assistente Inteligente Corporativo",
        "status": "online",
        "documentation": "/docs"
    }


@app.get("/health", tags=["Monitoramento"])
async def health_check():
    return {
        "status": "healthy",
        "service": "assistente-inteligente",
        "version": "0.2.0"
    }


@app.post(
    "/chat",
    response_model=ChatResponse,
    tags=["Atendimento"]
)
async def create_chat(request: ChatRequest):

    return ChatResponse(
        status="received",
        message=(
            "Pergunta recebida com sucesso. "
            "A integração com o modelo de IA será adicionada "
            "nas próximas etapas."
        ),
        question=request.question,
        session_id=request.session_id
    )
