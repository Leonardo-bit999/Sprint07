from google import genai

from backend.app.core.config import get_settings


class GeminiService:
    """
    Serviço responsável pela comunicação
    com os modelos Gemini.
    """

    def __init__(self):
        settings = get_settings()

        self.model = settings.gemini_model

        self.client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())

    def generate_response(self, prompt: str) -> str:
        """
        Envia um prompt ao Gemini e retorna o texto gerado.
        """

        response = self.client.models.generate_content(
            model=self.model, contents=prompt
        )

        if not response.text:
            raise RuntimeError("O modelo Gemini não retornou uma resposta textual.")

        return response.text

    def close(self):
        """Encerra a conexão do cliente."""
        self.client.close()
