from pathlib import Path
import csv

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from document_classifier import classify_document


TEXT_DIR = Path("data/text")
OUTPUT_FILE = Path("data/classification_comparison.csv")


print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


CATEGORY_EXAMPLES = {
  "exam_notice": [
    "The Commission will conduct the following examination.",
    "The examination will be held in September 2026.",
    "Schedule of examination and examination dates.",
    "The examination is scheduled to commence from..."
  ],

  "recruitment": [
    "Applications are invited for recruitment to the following posts.",
    "Candidates are invited to apply for various vacancies.",
    "Educational qualification and eligibility criteria for the post.",
    "Online applications are invited from eligible candidates."
  ],

  "result": [
    "Declaration of final result of the examination.",
    "The result of the examination is declared.",
    "Candidates shortlisted based on their performance.",
    "Final merit list of selected candidates."
  ],

  "admit_card": [
    "Candidates can download their admit cards.",
    "Admission certificates are available for download.",
    "Candidates are required to download their hall ticket."
  ],

  "answer_key": [
    "Provisional answer key is available.",
    "Candidates may raise objections to the answer key.",
    "Response sheets and answer keys are available."
  ]
}


CATEGORY_NAMES = list(CATEGORY_EXAMPLES.keys())


print("Creating category embeddings...")

# CATEGORY_TEXTS = list(CATEGORY_EXAMPLES.values())

examples = []
example_categories = []

for category, texts in CATEGORY_EXAMPLES.items():

    for text in texts:
        examples.append(text)
        example_categories.append(category)

CATEGORY_EMBEDDINGS = model.encode(
    # CATEGORY_TEXTS,
    examples,
    normalize_embeddings=True
)


def classify_with_embeddings(text):

    document_embedding = model.encode(
        [text],
        normalize_embeddings=True
    )

    similarities = cosine_similarity(
        document_embedding,
        CATEGORY_EMBEDDINGS
    )[0]

    scores = dict(
        zip(CATEGORY_NAMES, similarities)
    )

    predicted_category = max(
        scores,
        key=scores.get
    )

    return predicted_category, scores


rows = []

text_files = sorted(TEXT_DIR.glob("*.txt"))

print(f"\nFound {len(text_files)} text files.\n")


for index, text_file in enumerate(text_files, start=1):

    print(
        f"[{index}/{len(text_files)}] "
        f"Processing {text_file.name}"
    )

    try:

        text = text_file.read_text(
            encoding="utf-8"
        )

        rule_result = classify_document(text)

        rule_category = rule_result["category"]
        rule_score = rule_result["score"]
        rule_scores = rule_result["scores"]

        embedding_category, embedding_scores = (
            classify_with_embeddings(text)
        )

        embedding_score = embedding_scores[
            embedding_category
        ]

        row = {
            "file": text_file.name,

            "rule_category": rule_category,
            "rule_score": rule_score,

            "embedding_category": embedding_category,
            "embedding_score": round(
                float(embedding_score),
                4
            ),
        }

        # Add rule scores
        for category in CATEGORY_NAMES:

            row[f"{category}_rule"] = rule_scores.get(
                category,
                0
            )

        # Add embedding scores
        for category in CATEGORY_NAMES:

            row[f"{category}_embedding"] = round(
                float(
                    embedding_scores.get(
                        category,
                        0
                    )
                ),
                4
            )

        rows.append(row)

    except Exception as e:

        print(
            f"ERROR processing {text_file.name}: {e}"
        )


# --------------------------------------------------
# Write CSV
# --------------------------------------------------

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)


fieldnames = [
    "file",
    "rule_category",
    "rule_score",
    "embedding_category",
    "embedding_score",
]


for category in CATEGORY_NAMES:

    fieldnames.append(
        f"{category}_rule"
    )

    fieldnames.append(
        f"{category}_embedding"
    )


with OUTPUT_FILE.open(
    "w",
    newline="",
    encoding="utf-8"
) as csv_file:

    writer = csv.DictWriter(
        csv_file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    writer.writerows(rows)


print("\n" + "=" * 70)
print("DONE")
print("=" * 70)

print(f"Files processed : {len(rows)}")
print(f"CSV created     : {OUTPUT_FILE}")