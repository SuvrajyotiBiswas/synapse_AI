from pathlib import Path
import numpy as np
import pandas as pd
import faiss
import time

ROOT = Path(__file__).resolve().parents[1]

EMBEDDINGS = ROOT / "data/processed/synapse_full_embeddings"
INVENTORY = ROOT / "data/processed/synapse_embedding_inventory.csv"
OUTPUT = ROOT / "indexes"

OUTPUT.mkdir(parents=True, exist_ok=True)

INDEX_PATH = OUTPUT / "synapse_400k_experimental.faiss"

print("=== SYNAPSE FULL KNOWLEDGE INDEX ===", flush=True)

start = time.time()

metadata = pd.read_csv(
    INVENTORY,
    usecols=["source_file", "record_id"],
    dtype=str
)

files = sorted(EMBEDDINGS.glob("embeddings_*.npy"))

assert len(files) == 81, "Expected 81 embedding batches"

index = faiss.IndexFlatIP(384)

total = 0

for i, file in enumerate(files, 1):
    vectors = np.load(file).astype("float32")

    assert vectors.ndim == 2
    assert vectors.shape[1] == 384

    index.add(np.ascontiguousarray(vectors))

    total += len(vectors)

    print(
        f"Indexed {i}/{len(files)} batches | "
        f"{total:,} vectors",
        flush=True
    )

assert total == len(metadata), "Metadata/vector count mismatch"

faiss.write_index(index, str(INDEX_PATH))

print("\n=== INDEX BUILD COMPLETE ===")
print("Total indexed vectors:", index.ntotal)
print("Dimensions:", index.d)
print("FAISS index:", INDEX_PATH)
print("Metadata inventory:", INVENTORY)
print("Time (minutes):", round((time.time()-start)/60, 2))
print("STATUS: SUCCESS")
