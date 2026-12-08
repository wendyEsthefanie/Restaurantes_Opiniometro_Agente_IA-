"""Módulo Cerebro: encapsula las llamadas al LLM (Google Gemini)."""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


class GeminiBrain:
    def __init__(self, model_name: str = "gemini-3.5-flash-lite"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("No se encontró GEMINI_API_KEY en el archivo .env")
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def generar_respuesta(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        """Ejecuta una llamada controlada a Gemini."""
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=temperature,
            ),
        )
        return response.text.strip()