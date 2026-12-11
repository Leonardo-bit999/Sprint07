from backend.app.services.gemini_service import GeminiService


def main():
    gemini = GeminiService()

    try:
        resposta = gemini.generate_response(
            "Responda em português: qual é a função de uma API REST?"
        )

        print("\nRESPOSTA DO GEMINI")
        print("=" * 50)
        print(resposta)

    except Exception as erro:
        print(f"Erro durante a comunicação: {erro}")

    finally:
        gemini.close()


if __name__ == "__main__":
    main()
