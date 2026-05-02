from pathlib import Path
import chromadb
from src.kb_loader import load_kb
from src.ollama_utils import get_embedding

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "supportai_kb"


def get_client():
    """Crée le client Chroma local."""
    return chromadb.PersistentClient(path=CHROMA_PATH)


def get_collection():
    """Récupère ou crée la collection Chroma locale."""
    client = get_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def reset_collection():
    """Supprime puis recrée la collection pour éviter les anciens index incompatibles."""
    client = get_client()
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def build_vector_store(kb_path: Path | str = "data/knowledge_base.csv") -> int:
    """Indexe la base de connaissance dans ChromaDB."""
    df = load_kb(kb_path)
    collection = reset_collection()

    ids = [str(row["id"]) for _, row in df.iterrows()]
    documents = [row["content"] for _, row in df.iterrows()]
    metadatas = [
        {
            "category": str(row["category"]),
            "question": str(row["question"]),
            "answer": str(row["answer"]),
            "keywords": str(row["keywords"]),
            "last_updated": str(row["last_updated"]),
        }
        for _, row in df.iterrows()
    ]
    embeddings = [get_embedding(document) for document in documents]

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )
    return len(ids)


def get_index_count() -> int:
    collection = get_collection()
    return collection.count()


def search_knowledge(question: str, n_results: int = 3) -> list[dict]:
    """Recherche les passages les plus pertinents dans la KB."""
    collection = get_collection()
    if collection.count() == 0:
        return []

    query_embedding = get_embedding(question)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    candidates = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for idx, doc_id in enumerate(ids):
        distance = float(distances[idx]) if idx < len(distances) else 1.0
        # Avec une distance cosine, plus la distance est basse, mieux c'est.
        similarity = max(0.0, min(1.0, 1.0 - distance))
        metadata = metadatas[idx] or {}
        candidates.append(
            {
                "id": doc_id,
                "document": documents[idx],
                "category": metadata.get("category", ""),
                "question": metadata.get("question", ""),
                "answer": metadata.get("answer", ""),
                "keywords": metadata.get("keywords", ""),
                "similarity": round(similarity, 3),
                "distance": round(distance, 3),
            }
        )
    return candidates
