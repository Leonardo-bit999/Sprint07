from backend.app.services.history_service import HistoryService

history = HistoryService()

sources = [
    {
        "documento": "02_acesso_servidores.txt",
        "categoria": "Acessos",
        "identificador": "F1",
    }
]

interaction_id = history.save_interaction(
    session_id="teste-001",
    question="Como solicitar acesso a um servidor?",
    answer="A solicitação deve conter os dados necessários e passar pela aprovação responsável.",
    sources=sources,
)

print("Interação salva:", interaction_id)

records = history.get_history()

print("\nHistórico:")
for record in records:
    print(record)
