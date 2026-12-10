from fastapi import FastAPI

# Inicialização da aplicação
app = FastAPI(
    title="Assistente Inteligente Corporativo",
    description="API para atendimento interno utilizando Inteligência Artificial.",
    version="0.1.0",
)


# Rota principal
@app.get("/", tags=["Início"])
async def home():
    return {
        "message": "Assistente Inteligente Corporativo",
        "status": "online",
        "documentation": "/docs",
    }


# Rota de monitoramento
@app.get("/health", tags=["Monitoramento"])
async def health_check():
    return {
        "status": "healthy",
        "service": "assistente-inteligente",
        "version": "0.1.0",
    }
