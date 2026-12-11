from backend.app.services.workflow_service import WorkflowService

workflow = WorkflowService()


print("Criando chamado de teste...\n")

ticket = workflow.create_ticket(
    session_id="teste-workflow-001",
    solicitante="Leonardo (teste)",
    sistema="Sistema financeiro",
    descricao=(
        "Não consigo acessar o sistema financeiro " "após a última atualização."
    ),
    impacto="alto",
)

print("CHAMADO CRIADO:")
print(ticket)


print("\nCHAMADOS REGISTRADOS:")

tickets = workflow.list_tickets()

for item in tickets:
    print(item)


print("\nNOTIFICAÇÕES REGISTRADAS:")

notifications = workflow.list_notifications()

for notification in notifications:
    print(notification)
