import chromadb
from pathlib import Path


def semantic_search(query, top_k=5):
    base_dir = Path(__file__).resolve().parents[2]

    client = chromadb.PersistentClient(
        path=str(base_dir / "chroma_db")
    )

    collection = client.get_collection("faq_collection")

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    for i in range(len(results["ids"][0])):
        metadata = results["metadatas"][0][i]

        matches.append({
            "question": metadata["question"],
            "answer": metadata["answer"],
            "distance": results["distances"][0][i]
        })

    return matches
