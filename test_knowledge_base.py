from backend.app.services.knowledge_base import KnowledgeBase


def main():
    # Inicializa a base de conhecimento
    knowledge_base = KnowledgeBase(device="cpu")

    # Carrega documentos e constrói o índice
    print("\nCONSTRUINDO BASE DE CONHECIMENTO")
    print("=" * 50)

    information = knowledge_base.build_index()

    print("\nRESULTADO DO PROCESSAMENTO")
    print("=" * 50)

    for item, value in information.items():
        print(f"{item}: {value}")

    # Executa uma pesquisa
    pergunta = "Quais informações devem constar na solicitação de acesso a um servidor e quem precisa aprová-la?"

    print("\nPERGUNTA:")
    print(pergunta)

    results = knowledge_base.search(query=pergunta, top_k=3)

    print("\nRESULTADOS ENCONTRADOS")
    print("=" * 50)

    for position, result in enumerate(results, start=1):

        print(f"\nRESULTADO {position}")
        print(f"Similaridade: {result['similaridade']:.4f}")
        print(f"Documento: {result['documento']}")
        print(f"Categoria: {result['categoria']}")
        print(f"Posição: {result['posicao']}")
        print(f"Conteúdo:\n{result['conteudo']}")


if __name__ == "__main__":
    main()
