from pathlib import Path

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)

CATEGORY_EXAMPLES = {
    "exam_notice": """
        Government notification regarding conducting an examination,
        examination dates, examination schedule, shifts, sessions,
        and when or where an examination will be held.
    """,

    "recruitment": """
        Government job recruitment notification containing vacancies,
        posts, educational qualifications, eligibility criteria,
        age limit, salary, application process and selection process.
    """,

    "result": """
        Government examination result notification declaring results,
        merit lists, cutoff marks, shortlisted candidates,
        selected candidates or final allocation.
    """,

    "admit_card": """
        Notification regarding admit cards, admission certificates,
        hall tickets, examination centres and downloading documents
        required to appear for an examination.
    """,

    "answer_key": """
        Notification regarding provisional or final answer keys,
        response sheets, objections and answers to examination questions.
    """
}

category_names = list(CATEGORY_EXAMPLES.keys())
category_texts = list(CATEGORY_EXAMPLES.values())
category_embeddings = model.encode(
    category_texts,
    normalize_embeddings= True
)

def classify_using_embeddings(text):
    document_embedding = model.encode(
        [text],
        normalize_embeddings=True
    )
    similarities = cosine_similarity(
        document_embedding,
        category_embeddings
    )[0]
    scores = dict(zip(category_names, similarities))
    predicted_category = max(scores, key=scores.get)
    return predicted_category, scores

if __name__ == "__main__":
    file = Path("data/text/N1.txt")
    text = file.read_text(encoding="utf-8")
    category, scores = classify_using_embeddings(text)
    print("\nPrediction:")
    print(category)
    print("\nSimilarity:")

    for name, score in sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    ):
        print(f"{name:15} {score:.4f}")