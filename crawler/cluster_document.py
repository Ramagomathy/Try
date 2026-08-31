from pathlib import Path

import pandas as pd

from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

TEXT_DIR = Path("data/text")

OUTPUT_CSV = Path(
    "data/document_clusters.csv"
)

MODEL_NAME = "all-MiniLM-L6-v2"
NUMBER_OF_CLUSTERS = 6
print("Looking for text files...")

text_files = sorted(
    TEXT_DIR.glob("*.txt")
)

print(
    f"Found {len(text_files)} documents."
)

if not text_files:
    raise RuntimeError(
        f"No .txt files found in {TEXT_DIR}"
    )


documents = []
filenames = []
for text_file in text_files:

    try:

        text = text_file.read_text(
            encoding="utf-8"
        )

        # if len(text.strip()) < 100:
        #     print(
        #         f"Skipping small file: "
        #         f"{text_file.name}"
        #     )
        #     continue

        documents.append(text)
        filenames.append(text_file.name)

    except Exception as e:

        print(
            f"Could not read "
            f"{text_file.name}: {e}"
        )


print(
    f"Loaded {len(documents)} documents."
)

print("\nLoading embedding model...")

model = SentenceTransformer(
    MODEL_NAME
)
print("\nGenerating embeddings...")

embeddings = model.encode(
    documents,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)

print(
    "\nEmbedding shape:",
    embeddings.shape
)
print("\nRunning PCA...")

pca = PCA(
    n_components=2,
    random_state=42
)

reduced_embeddings = pca.fit_transform(
    embeddings
)

print(
    "Reduced shape:",
    reduced_embeddings.shape
)

print(
    f"\nCreating {NUMBER_OF_CLUSTERS} clusters..."
)

kmeans = KMeans(
    n_clusters=NUMBER_OF_CLUSTERS,
    random_state=42,
    n_init=10
)

cluster_numbers = kmeans.fit_predict(
    embeddings
)

score= silhouette_score(
    embeddings,
    cluster_numbers
)
print(
    f"Silhouette score: {score:.4f}"
)

results = pd.DataFrame({
    "file": filenames,
    "cluster": cluster_numbers,
    "x": reduced_embeddings[:, 0],
    "y": reduced_embeddings[:, 1]
})

OUTPUT_CSV.parent.mkdir(
    parents=True,
    exist_ok=True
)

results.to_csv(
    OUTPUT_CSV,
    index=False
)
print("\n" + "=" * 70)
print("CLUSTER SUMMARY")
print("=" * 70)


for cluster_id in sorted(
    results["cluster"].unique()
):

    cluster_documents = results[
        results["cluster"] == cluster_id
    ]

    print(
        f"\nCluster {cluster_id}"
        f" ({len(cluster_documents)} documents)"
    )

    for filename in cluster_documents[
        "file"
    ].head(10):

        print(
            f"   - {filename}"
        )


print("\n" + "=" * 70)

print(
    f"Results saved to: {OUTPUT_CSV}"
)