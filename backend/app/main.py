import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Query
from google.genai import errors

from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.services.gemini_service import GeminiService
from backend.app.services.knowledge_base import KnowledgeBase
from backend.app.services.rag_service import RAGService
from backend.app.services.history_service import HistoryService
from backend.app.schemas.history import HistoryResponse
from backend.app.schemas.tickets import TicketCreate, TicketResponse, TicketListResponse
from backend.app.services.workflow_service import WorkflowService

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

    # Inicializa o serviço de histórico
    history_service = HistoryService()
    workflow_service = WorkflowService()

    # Disponibiliza os serviços para os endpoints
    app.state.rag_service = rag_service
    app.state.gemini_service = gemini_service
    app.state.history_service = history_service
    app.state.workflow_service = workflow_service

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
    history_service = http_request.app.state.history_service

    try:
        # Processa a pergunta utilizando o RAG
        result = rag_service.answer_question(request.question)

        # Registra a interação no banco de dados
        interaction_id = history_service.save_interaction(
            session_id=request.session_id,
            question=request.question,
            answer=result["answer"],
            sources=result.get("sources", []),
            status="success",
        )

        logger.info("Interação %s registrada no histórico.", interaction_id)

        # Retorna a resposta ao usuário
        return ChatResponse(
            status="success",
            message="Atendimento processado e registrado com sucesso.",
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


@app.get("/history", response_model=HistoryResponse, tags=["Histórico"])
def read_history(
    http_request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    session_id: str | None = Query(default=None, min_length=1, max_length=100),
):
    history_service = http_request.app.state.history_service

    try:
        records = history_service.get_history(limit=limit, session_id=session_id)

        interactions = []

        for record in records:
            interactions.append(
                {
                    "id": record["id"],
                    "session_id": record["session_id"],
                    "question": record["pergunta"],
                    "answer": record["resposta"],
                    "sources": record["fontes"],
                    "status": record["status"],
                    "created_at": record["criado_em"],
                }
            )

        return HistoryResponse(count=len(interactions), interactions=interactions)

    except Exception as exc:
        logger.exception("Erro ao consultar histórico.")

        raise HTTPException(
            status_code=500, detail="Não foi possível consultar o histórico."
        ) from exc


@app.post("/tickets", response_model=TicketResponse, status_code=201, tags=["Chamados"])
def create_ticket(request: TicketCreate, http_request: Request):

    workflow_service = http_request.app.state.workflow_service

    try:
        ticket = workflow_service.create_ticket(
            session_id=request.session_id,
            solicitante=request.solicitante,
            sistema=request.sistema,
            descricao=request.descricao,
            impacto=request.impacto,
        )

        logger.info("Chamado %s criado com sucesso.", ticket["protocolo"])

        return ticket

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    except Exception as exc:
        logger.exception("Erro ao criar chamado.")

        raise HTTPException(
            status_code=500, detail="Não foi possível registrar o chamado."
        ) from exc


@app.get("/tickets", response_model=TicketListResponse, tags=["Chamados"])
def read_tickets(
    http_request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    status: str | None = Query(
        default=None, pattern="^(aberto|em_andamento|resolvido|cancelado)$"
    ),
):

    workflow_service = http_request.app.state.workflow_service

    try:
        tickets = workflow_service.list_tickets(limit=limit, status=status)

        return TicketListResponse(count=len(tickets), tickets=tickets)

    except Exception as exc:
        logger.exception("Erro ao consultar chamados.")

        raise HTTPException(
            status_code=500, detail="Não foi possível consultar os chamados."
        ) from exc
