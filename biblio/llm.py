"""Appel du LLM (Anthropic ou API compatible OpenAI)."""
import os

from . import config


class LLM:
    def generate(self, system: str, user: str) -> str:
        raise NotImplementedError


class AnthropicLLM(LLM):
    def __init__(self, model):
        import anthropic
        self.client = anthropic.Anthropic()  # lit ANTHROPIC_API_KEY
        self.model = model

    def generate(self, system, user):
        resp = self.client.messages.create(
            model=self.model, max_tokens=1000, temperature=0.1,
            system=system, messages=[{"role": "user", "content": user}],
        )
        return "".join(b.text for b in resp.content if b.type == "text")


class OpenAILLM(LLM):
    """API OpenAI, ou toute API compatible (ex. Groq) via base_url."""
    def __init__(self, model, base_url=None, api_key=None):
        from openai import OpenAI
        kwargs = {}
        if base_url:
            kwargs["base_url"] = base_url
        if api_key:
            kwargs["api_key"] = api_key
        self.client = OpenAI(**kwargs)  # sinon lit OPENAI_API_KEY
        self.model = model

    def generate(self, system, user):
        resp = self.client.chat.completions.create(
            model=self.model, temperature=0.1,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return resp.choices[0].message.content


class EchoLLM(LLM):
    """LLM factice pour tests hors-ligne."""
    def generate(self, system, user):
        return "Reponse de test d'apres le contexte [1]."


def get_llm(provider=None, model=None) -> LLM:
    provider = provider or config.LLM_PROVIDER
    model = model or config.LLM_MODEL
    if provider == "anthropic":
        return AnthropicLLM(model)
    if provider == "openai":
        return OpenAILLM(model)
    if provider == "groq":
        key = os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("Cle Groq manquante : definir GROQ_API_KEY dans .env")
        return OpenAILLM(model, base_url="https://api.groq.com/openai/v1", api_key=key)
    if provider == "echo":
        return EchoLLM()
    raise ValueError(f"LLM_PROVIDER inconnu : {provider}")
