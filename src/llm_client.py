import os
import litellm
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    def __init__(self, model: str = "openrouter/openrouter/free"):
        self.model = model

    def call(self, messages, temperature: float = 0.3, max_tokens: int = 2000):
        try:
            response = litellm.completion(
                model=self.model,
                messages=messages,
                api_key="xxxxx",
                temperature=temperature,
                max_tokens=max_tokens,
            )

            print("response from llm::",response)
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"