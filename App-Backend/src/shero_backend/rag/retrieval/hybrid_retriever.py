from .semantic_retriever import semantic_search
from .keyword_retriever import keyword_search


def hybrid_search(query, top_k=3):
    if not query.strip():
        return []

    dense_results = semantic_search(query, 10)
    keyword_results = keyword_search(query, 10)

    scores = {}
    faqs = {}

    for results in [dense_results, keyword_results]:
        for rank, faq in enumerate(results, start=1):
            question = faq["question"]

            if question not in scores:
                scores[question] = 0
                faqs[question] = faq

            scores[question] += 1 / (60 + rank)

    ranked = sorted(scores, key=scores.get, reverse=True)
    final_results = []

    for question in ranked[:top_k]:
        final_results.append(faqs[question])

    if final_results:
        return final_results

    return keyword_search(
        query,
        top_k,
        file_name="alternate_faq.csv"
    )