import httpx

from app.core.config import settings

from app.core.exceptions import (
    LLMUnavailableException,
    LLMTimeoutException,
    LLMResponseException,
    LLMInputException
)


class LLMClient:

    async def _request(self, method, endpoint, payload=None):

        url = f"{settings.LLM_BASE_URL.rstrip('/')}/{endpoint}"

        headers = {}
        api_key = settings.LLM_API_KEY.get_secret_value()

        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        try:
            async with httpx.AsyncClient(
                timeout=settings.LLM_TIMEOUT,
                headers=headers
            ) as client:

                response = await client.request(
                    method,
                    url,
                    json=payload
                )

                response.raise_for_status()
                data = response.json()

                if not isinstance(data, dict):
                    raise LLMResponseException()

                return data

        except httpx.TimeoutException:
            raise LLMTimeoutException()

        except httpx.HTTPStatusError as error:
            if error.response.status_code in (400, 422):
                raise LLMInputException()

            if error.response.status_code == 503:
                raise LLMUnavailableException()

            raise LLMResponseException()

        except httpx.RequestError:
            raise LLMUnavailableException()

        except ValueError:
            raise LLMResponseException()

    async def generate(self, messages):

        payload = {
            "model": settings.LLM_MODEL_NAME,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 128
        }

        data = await self._request(
            "POST",
            "chat/completions",
            payload
        )

        try:
            content = data["choices"][0]["message"]["content"]

            if not isinstance(content, str) or not content.strip():
                raise LLMResponseException()

            return content

        except (KeyError, IndexError, TypeError):
            raise LLMResponseException()

    async def health(self):

        data = await self._request("GET", "models")

        try:
            available_models = [
                model["id"] for model in data["data"]
            ]

        except (KeyError, TypeError):
            raise LLMResponseException()

        if settings.LLM_MODEL_NAME not in available_models:
            raise LLMUnavailableException()