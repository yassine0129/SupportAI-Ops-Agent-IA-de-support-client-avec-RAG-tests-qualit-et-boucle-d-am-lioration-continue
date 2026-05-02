from pathlib import Path
import pandas as pd

KB_PATH = Path("data/knowledge_base.csv")


def load_kb(path: Path | str = KB_PATH) -> pd.DataFrame:
    """Charge la base de connaissance et crée une colonne de texte exploitable pour le RAG."""
    df = pd.read_csv(path)
    required_columns = {"id", "category", "question", "answer", "keywords", "last_updated"}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans la KB : {missing}")

    df = df.fillna("")
    df["content"] = df.apply(
        lambda row: (
            f"Catégorie: {row['category']}\n"
            f"Question type: {row['question']}\n"
            f"Réponse officielle: {row['answer']}\n"
            f"Mots-clés: {row['keywords']}\n"
            f"Dernière mise à jour: {row['last_updated']}"
        ),
        axis=1,
    )
    return df


def add_kb_entry(category: str, question: str, answer: str, keywords: str, path: Path | str = KB_PATH) -> int:
    """Ajoute une nouvelle entrée dans le CSV de base de connaissance."""
    path = Path(path)
    df = load_kb(path)
    new_id = int(df["id"].max()) + 1 if not df.empty else 1

    new_row = {
        "id": new_id,
        "category": category.strip(),
        "question": question.strip(),
        "answer": answer.strip(),
        "keywords": keywords.strip(),
        "last_updated": pd.Timestamp.today().strftime("%Y-%m-%d"),
    }

    updated = pd.concat([df.drop(columns=["content"]), pd.DataFrame([new_row])], ignore_index=True)
    updated.to_csv(path, index=False)
    return new_id
