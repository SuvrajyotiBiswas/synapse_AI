from pathlib import Path
import time
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/processed/synapse_embedding_inventory.csv"
OUT = ROOT / "data/processed/synapse_full_embeddings"
OUT.mkdir(parents=True, exist_ok=True)

BATCH_ROWS = 5000
ENCODE_BATCH = 16

if not SOURCE.exists():
    raise FileNotFoundError(
        "Step 95 inventory missing: " + str(SOURCE)
    )

if not torch.cuda.is_available():
    raise RuntimeError("CUDA unavailable. GPU processing not started.")

print("Loading SYNAPSE model...", flush=True)

model = SentenceTransformer(
    str(ROOT / "models/synapse_similarity_model"),
    device="cuda"
)

df = pd.read_csv(SOURCE, keep_default_na=False)
assert "text" in df.columns

total = len(df)
chunks = (total + BATCH_ROWS - 1) // BATCH_ROWS

print("GPU:", torch.cuda.get_device_name(0), flush=True)
print("Total texts:", total, flush=True)
print("Total chunks:", chunks, flush=True)

start = time.time()

for i in range(chunks):
    output = OUT / f"embeddings_{i:04d}.npy"
    begin = i * BATCH_ROWS
    end = min(begin + BATCH_ROWS, total)
    expected = end - begin

    if output.exists():
        try:
            arr = np.load(output, mmap_mode="r")
            if arr.shape == (expected, 384):
                print(
                    f"Skipping completed chunk {i+1}/{chunks}",
                    flush=True
                )
                continue
        except Exception:
            pass

    texts = df["text"].iloc[begin:end].astype(str).tolist()

    embeddings = model.encode(
        texts,
        batch_size=ENCODE_BATCH,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    if embeddings.shape != (expected, 384):
        raise RuntimeError("Unexpected embedding shape")

    temp = OUT / f"embeddings_{i:04d}.tmp.npy"
    np.save(temp, embeddings.astype(np.float32))
    temp.replace(output)

    elapsed = time.time() - start

    print(
        f"Completed {i+1}/{chunks} | "
        f"Rows {end}/{total} | "
        f"Elapsed {elapsed/60:.2f} min",
        flush=True
    )

print("GPU EMBEDDING JOB COMPLETE", flush=True)
print("Total time:", round((time.time()-start)/60, 2), "minutes")
