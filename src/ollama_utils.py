import os
from functools import lru_cache

import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2:3b")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")


class OllamaConnectionError(RuntimeError):
    pass


def _post(endpoint: str, payload: dict) -> dict:
    """Appelle l'API locale Ollama avec un message d'erreur compréhensible."""
    url = f"{OLLAMA_BASE_URL}{endpoint}"
    try:
        response = requests.post(url, json=payload, timeout=120)
    except requests.exceptions.ConnectionError as exc:
        raise OllamaConnectionError(
            "Impossible de contacter Ollama. Vérifie que l'application Ollama est installée et lancée. "
            "Puis lance : ollama pull llama3.2:3b et ollama pull nomic-embed-text."
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise OllamaConnectionError(
            "Ollama met trop longtemps à répondre. Le modèle est peut-être en cours de chargement ou ton ordinateur est lent."
        ) from exc

    if response.status_code != 200:
        raise RuntimeError(
            f"Erreur Ollama {response.status_code} : {response.text}. "
            f"Vérifie que les modèles sont installés : {CHAT_MODEL} et {EMBEDDING_MODEL}."
        )
    return response.json()


@lru_cache(maxsize=1)
def ollama_is_available() -> bool:
    """Teste rapidement si Ollama répond."""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except Exception:
        return False


def get_embedding(text: str) -> list[float]:
    """Transforme un texte en vecteur numérique avec Ollama en local."""
    clean_text = text.replace("\n", " ").strip()
    data = _post(
        "/api/embeddings",
        {
            "model": EMBEDDING_MODEL,
            "prompt": clean_text,
        },
    )
    embedding = data.get("embedding")
    if not embedding:
        raise RuntimeError("Ollama n'a pas renvoyé d'embedding. Vérifie le modèle d'embedding.")
    return embedding


def generate_answer(system_prompt: str, user_prompt: str) -> str:
    """Génère une réponse avec un modèle local Ollama."""
    prompt = f"{system_prompt}\n\n{user_prompt}".strip()
    data = _post(
        "/api/generate",
        {
            "model": CHAT_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
            },
        },
    )
    answer = data.get("response", "").strip()
    if not answer:
        raise RuntimeError("Ollama n'a pas généré de réponse. Vérifie le modèle de chat.")
    return answer
