from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..ingestion.faq_loader import load_faq
from ..ingestion.preprocessing import preprocess_faq


def keyword_search(query, top_k=5, file_name="faq.csv"):
    base_dir = Path(__file__).resolve().parents[2]
    file_path = base_dir / "data" / file_name

    if not file_path.exists():
        return []

    df = preprocess_faq(load_faq(file_path))

    if df.empty:
        return []

    vectorizer = TfidfVectorizer()
    faq_vectors = vectorizer.fit_transform(df["question"])
    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(query_vector, faq_vectors)[0]
    indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
    matches = []

    for i in indices:
        if scores[i] > 0:
            matches.append({
                "question": df.iloc[i]["question"],
                "answer": df.iloc[i]["answer"]
            })

    return matches