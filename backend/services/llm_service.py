"""
Servicio LLM hibrido: vLLM local (primario) + OpenAI/Claude (fallback).

Intenta primero con vLLM local (GPU), si falla cae a OpenAI,
y si tambien falla cae a Anthropic Claude.
"""

import logging
from typing import Optional

import httpx

from config import settings

logger = logging.getLogger(__name__)


class HybridLLMService:
    """Servicio LLM con fallback automatico."""

    def __init__(self):
        self._openai_client = None
        self._anthropic_client = None

    async def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int = 0,
        temperature: float = 0.0,
    ) -> tuple[str, str]:
        """
        Genera una respuesta usando el LLM disponible.

        Returns:
            Tupla (respuesta_texto, proveedor_usado)
        """
        max_tokens = max_tokens or settings.LLM_MAX_TOKENS
        temperature = temperature or settings.LLM_TEMPERATURE

        # 1. Intentar vLLM local
        try:
            response = await self._call_vllm(
                prompt, system_prompt, max_tokens, temperature
            )
            return response, "vllm_local"
        except Exception as e:
            logger.warning(f"vLLM no disponible: {e}")

        # 2. Fallback a OpenAI
        if settings.OPENAI_API_KEY:
            try:
                response = await self._call_openai(
                    prompt, system_prompt, max_tokens, temperature
                )
                return response, "openai_fallback"
            except Exception as e:
                logger.warning(f"OpenAI fallo: {e}")

        # 3. Fallback a Claude
        if settings.ANTHROPIC_API_KEY:
            try:
                response = await self._call_anthropic(
                    prompt, system_prompt, max_tokens, temperature
                )
                return response, "claude_fallback"
            except Exception as e:
                logger.warning(f"Anthropic fallo: {e}")

        raise RuntimeError(
            "Ningun proveedor LLM disponible. Verifica la configuracion "
            "de VLLM_API_URL, OPENAI_API_KEY o ANTHROPIC_API_KEY."
        )

    async def _call_vllm(
        self,
        prompt: str,
        system_prompt: str,
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Llama al servidor vLLM local via API compatible con OpenAI."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{settings.VLLM_API_URL}/v1/chat/completions",
                json={
                    "model": settings.VLLM_MODEL_NAME,
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def _call_openai(
        self,
        prompt: str,
        system_prompt: str,
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Llama a la API de OpenAI."""
        if self._openai_client is None:
            from openai import AsyncOpenAI
            self._openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await self._openai_client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return response.choices[0].message.content

    async def _call_anthropic(
        self,
        prompt: str,
        system_prompt: str,
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Llama a la API de Anthropic Claude."""
        if self._anthropic_client is None:
            from anthropic import AsyncAnthropic
            self._anthropic_client = AsyncAnthropic(
                api_key=settings.ANTHROPIC_API_KEY
            )

        response = await self._anthropic_client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=max_tokens,
            system=system_prompt if system_prompt else "",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    async def health_check(self) -> dict:
        """Verifica el estado de cada proveedor LLM."""
        status = {"vllm": "unknown", "openai": "unknown", "anthropic": "unknown"}

        # vLLM / Ollama
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                # Intenta /health (vLLM) y fallback a / (Ollama)
                for path in ("/health", "/"):
                    try:
                        r = await client.get(f"{settings.VLLM_API_URL}{path}")
                        if r.status_code == 200:
                            status["vllm"] = "healthy"
                            break
                    except Exception:
                        continue
                else:
                    status["vllm"] = "unhealthy"
        except Exception:
            status["vllm"] = "unavailable"

        # OpenAI
        status["openai"] = "configured" if settings.OPENAI_API_KEY else "not_configured"

        # Anthropic
        status["anthropic"] = (
            "configured" if settings.ANTHROPIC_API_KEY else "not_configured"
        )

        return status


# Singleton
llm_service = HybridLLMService()
