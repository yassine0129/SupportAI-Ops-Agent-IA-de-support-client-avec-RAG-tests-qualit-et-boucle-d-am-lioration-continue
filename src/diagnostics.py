def keyword_score(answer: str, expected_keywords: str) -> float:
    """Calcule un score simple basé sur la présence de mots-clés attendus."""
    if not expected_keywords:
        return 0.0

    answer_lower = answer.lower()
    keywords = [kw.strip().lower() for kw in expected_keywords.split() if kw.strip()]
    if not keywords:
        return 0.0

    found = sum(1 for kw in keywords if kw in answer_lower)
    return found / len(keywords)


def diagnose_error(question: str, answer: str, candidates: list[dict], expected_category: str = "", expected_keywords: str = "") -> str:
    """Donne une explication simple et lisible quand l'agent répond mal."""
    if not candidates:
        return "Index vide ou base de connaissance non disponible."

    top = candidates[0]
    top_similarity = top.get("similarity", 0)
    top_category = top.get("category", "")

    if top_similarity < 0.25:
        return "Probable manque de connaissance ou question trop éloignée de la base actuelle."

    if expected_category and expected_category.lower() != top_category.lower():
        return "Mauvaise récupération : la catégorie retrouvée ne correspond pas à la catégorie attendue."

    if expected_keywords and keyword_score(answer, expected_keywords) < 0.5:
        return "Réponse incomplète : les mots-clés attendus ne sont pas assez présents dans la réponse."

    if "je ne peux pas confirmer" in answer.lower() or "support humain" in answer.lower():
        return "Escalade correcte si l'information n'est pas suffisamment présente dans la KB."

    return "Pas d'erreur majeure détectée."
