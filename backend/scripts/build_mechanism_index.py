from pathlib import Path
import numpy as np
import pandas as pd
import faiss

root = Path.cwd()

inventory = pd.read_csv(
    root / "data/processed/synapse_embedding_inventory.csv",
    keep_default_na=False
)

folder = root / "data/processed/synapse_full_embeddings"
output = root / "indexes"

mask = (
    inventory["source_file"]
    == "03_natural_mechanisms.csv"
).to_numpy()

selected_indices = np.flatnonzero(mask)

print("=== SYNAPSE MECHANISM INDEX ===")
print("Mechanism records:", len(selected_indices))

assert len(selected_indices) == 50000

index = faiss.IndexFlatIP(384)

batch_size = 5000

for chunk_id, start in enumerate(
    range(0, len(inventory), batch_size)
):
    file = folder / f"embeddings_{chunk_id:04d}.npy"

    vectors = np.load(file, mmap_mode="r")

    end = start + len(vectors)

    local_mask = mask[start:end]

    if local_mask.any():
        selected = np.asarray(
            vectors[local_mask],
            dtype=np.float32
        )

        index.add(np.ascontiguousarray(selected))

    print(
        f"Processed batch {chunk_id + 1}/81",
        flush=True
    )

assert index.ntotal == 50000

index_path = output / "synapse_50k_mechanisms.faiss"

metadata_path = output / "synapse_50k_mechanisms_metadata.csv"

faiss.write_index(index, str(index_path))

inventory.loc[mask].reset_index(drop=True).to_csv(
    metadata_path,
    index=False
)

print("\n=== SUCCESS ===")
print("Indexed mechanisms:", index.ntotal)
print("Index:", index_path)
print("Metadata:", metadata_path)
