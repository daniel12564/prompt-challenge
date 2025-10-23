import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)


class LLMService:
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LLMService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            api_key = settings.OPENAI_API_KEY
            self.client = OpenAI(api_key=api_key)

            self._initialized = True

    def generate_response(self, prompt: str) -> str:
        """Generate response using OpenAI GPT model"""
        try:
            response = self.client.chat.completions.create(
                model='gpt-4o-mini',
                messages=[
                    {"role": "user", "content": prompt}
                ],
                # input=prompt,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f'Error generating response: {str(e)}')
            return f'Sorry but we cannot process your request: {str(e)}'
