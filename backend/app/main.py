import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from google.genai import errors

from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.services.gemini_service import GeminiService
from backend.app.services.knowledge_base import KnowledgeBase
from backend.app.services.rag_service import RAGService

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Inicializa os serviços uma única vez
    durante o ciclo de vida da aplicação.
    """

    logger.info("Inicializando base de conhecimento...")

    knowledge_base = KnowledgeBase(device="cpu")

    index_info = knowledge_base.build_index()

    logger.info(
        "Base carregada: %s documentos, %s chunks e %s vetores.",
        index_info["documents"],
        index_info["chunks"],
        index_info["vectors"],
    )

    gemini_service = GeminiService()

    rag_service = RAGService(
        knowledge_base=knowledge_base, gemini_service=gemini_service, top_k=5
    )

    app.state.rag_service = rag_service
    app.state.gemini_service = gemini_service

    logger.info("Assistente Inteligente inicializado.")

    try:
        yield
    finally:
        gemini_service.close()
        logger.info("Serviços encerrados.")


app = FastAPI(
    title="Assistente Inteligente Corporativo",
    description=(
        "API para atendimento interno utilizando " "RAG e Inteligência Artificial."
    ),
    version="0.4.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Início"])
async def home():
    return {
        "message": "Assistente Inteligente Corporativo",
        "status": "online",
        "documentation": "/docs",
    }


@app.get("/health", tags=["Monitoramento"])
async def health_check():
    return {
        "status": "healthy",
        "service": "assistente-inteligente",
        "version": "0.4.0",
    }


@app.post("/chat", response_model=ChatResponse, tags=["Atendimento"])
def create_chat(request: ChatRequest, http_request: Request):

    rag_service = http_request.app.state.rag_service

    try:
        result = rag_service.answer_question(request.question)

        return ChatResponse(
            status="success",
            message="Atendimento processado com sucesso.",
            question=request.question,
            answer=result["answer"],
            session_id=request.session_id,
            sources=result.get("sources", []),
            chunks_retrieved=result.get("chunks_retrieved", 0),
        )

    except errors.APIError as exc:
        logger.exception("Erro na comunicação com o Gemini.")

        raise HTTPException(
            status_code=502,
            detail=(
                "O serviço de Inteligência Artificial "
                "está temporariamente indisponível."
            ),
        ) from exc

    except Exception as exc:
        logger.exception("Erro durante o processamento do atendimento.")

        raise HTTPException(
            status_code=500, detail="Não foi possível processar a solicitação."
        ) from exc
