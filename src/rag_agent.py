from src.ollama_utils import generate_answer
from src.vector_store import search_knowledge

SYSTEM_PROMPT = """
Tu es un assistant IA de support client e-commerce.

Règles obligatoires :
1. Réponds uniquement à partir du contexte fourni.
2. Si l'information n'est pas dans le contexte, dis clairement que tu ne peux pas confirmer.
3. N'invente jamais de délai, politique commerciale, garantie ou condition de remboursement.
4. Si la demande est sensible, confuse ou hors périmètre, propose une escalade vers un humain.
5. Réponds en français, de manière claire, courte et professionnelle.
6. Ne mentionne pas que tu es un modèle d'IA.
""".strip()


def format_context(candidates: list[dict]) -> str:
    if not candidates:
        return "Aucun contexte disponible."

    blocks = []
    for candidate in candidates:
        blocks.append(
            f"[Source {candidate['id']} | Catégorie: {candidate['category']} | Score: {candidate['similarity']}]\n"
            f"Question type: {candidate['question']}\n"
            f"Réponse officielle: {candidate['answer']}\n"
            f"Mots-clés: {candidate['keywords']}"
        )
    return "\n\n".join(blocks)


def answer_question(question: str, n_results: int = 3) -> dict:
    """Répond à une question client avec une logique RAG."""
    candidates = search_knowledge(question, n_results=n_results)

    if not candidates:
        return {
            "answer": "La base de connaissance n'est pas encore indexée. Clique sur 'Reconstruire l’index' dans la barre latérale.",
            "sources": [],
            "confidence": 0,
        }

    best_similarity = candidates[0]["similarity"]

    if best_similarity < 0.20:
        return {
            "answer": "Je ne peux pas confirmer cette information avec la base de connaissance actuelle. Je recommande de transférer cette demande à un agent humain.",
            "sources": candidates,
            "confidence": round(best_similarity * 100),
        }

    context = format_context(candidates)
    user_prompt = f"""
Contexte disponible :
{context}

Question du client :
{question}

Réponds au client en 4 à 6 lignes maximum.
Si la réponse n'est pas certaine, indique-le et propose une escalade humaine.
""".strip()

    answer = generate_answer(SYSTEM_PROMPT, user_prompt)

    return {
        "answer": answer,
        "sources": candidates,
        "confidence": round(best_similarity * 100),
    }
