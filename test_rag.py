from backend.app.services.knowledge_base import KnowledgeBase
from backend.app.services.gemini_service import GeminiService
from backend.app.services.rag_service import RAGService


def main():
    knowledge_base = KnowledgeBase(device="cpu")

    gemini_service = GeminiService()

    try:
        print("\nCONSTRUINDO BASE DE CONHECIMENTO")
        print("=" * 55)

        information = knowledge_base.build_index()

        print(f"Documentos: {information['documents']}")
        print(f"Chunks: {information['chunks']}")
        print(f"Vetores FAISS: {information['vectors']}")

        rag_service = RAGService(
            knowledge_base=knowledge_base, gemini_service=gemini_service, top_k=5
        )

        questions = [
            "Quais informações devem constar na "
            "solicitação de acesso a um servidor e "
            "quem precisa aprová-la?",
            "Qual é o valor do auxílio alimentação " "oferecido pela empresa?",
        ]

        for question in questions:

            print("\n" + "=" * 55)
            print("PERGUNTA:")
            print(question)

            result = rag_service.answer_question(question)

            print("\nRESPOSTA DO ASSISTENTE:")
            print(result["answer"])

            print("\nFONTES IDENTIFICADAS:")
            for source in result["sources"]:
                print(f"- {source['documento']} " f"({source['identificador']})")

            print("\nDOCUMENTOS RECUPERADOS:")
            for document in result["retrieved_documents"]:
                print(
                    f"- {document['documento']} | "
                    f"Similaridade: "
                    f"{document['similaridade']:.4f}"
                )

    except Exception as error:
        print(f"Erro durante o teste: {error}")

    finally:
        gemini_service.close()


if __name__ == "__main__":
    main()
