
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors

# -----------------------------------------
# 1. LOAD API KEY
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

print("SYNAPSE GEMINI CONNECTION TEST")
print("=" * 45)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY not found in backend/.env"
    )

print("API key loaded successfully")

client = genai.Client(api_key=api_key)

# -----------------------------------------
# 2. FIND AVAILABLE FLASH MODELS
# -----------------------------------------

print("\nChecking available Gemini Flash models...")

available = []

try:
    for model in client.models.list():
        name = model.name.removeprefix("models/")

        if "flash" in name.lower():
            available.append(name)
            print(" -", name)

except errors.APIError as exc:
    print(f"\nUnable to list models: {exc}")
    raise SystemExit(1)

if not available:
    raise RuntimeError("No Gemini Flash models found")

# -----------------------------------------
# 3. MODEL PRIORITY
# -----------------------------------------

preferred = [
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
]

candidates = [
    name for name in preferred
    if name in available
]

if not candidates:
    raise RuntimeError(
        "None of the preferred Flash models are listed"
    )

# -----------------------------------------
# 4. TEST MODELS WITH FALLBACK
# -----------------------------------------

print("\nTesting Gemini connection...")

selected_model = None

for model_name in candidates:
    print(f"\nTrying: {model_name}")

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=(
                "Reply with exactly: "
                "SYNAPSE Gemini connected successfully."
            )
        )

        if response.text and response.text.strip():
            selected_model = model_name

            print("\nGemini response:")
            print(response.text)

            print("\nWorking model:", selected_model)
            break

        print("Model returned an empty response.")

    except errors.APIError as exc:
        print(
            f"Model unavailable or request failed "
            f"(HTTP {exc.code}): {exc.message}"
        )

        # Invalid credentials should be fixed,
        # not bypassed by trying another model.
        if exc.code in (401, 403):
            break

        # Rate limits should not trigger repeated
        # requests to multiple models.
        if exc.code == 429:
            break

    except Exception as exc:
        print(
            f"Unexpected error for {model_name}: "
            f"{type(exc).__name__}: {exc}"
        )
        break

# -----------------------------------------
# 5. FINAL RESULT
# -----------------------------------------

if selected_model:
    print("\n" + "=" * 45)
    print("GEMINI CONNECTION SUCCESSFUL")
    print("Selected model:", selected_model)
    print("STEP 10.16.48 COMPLETE")
else:
    print("\n" + "=" * 45)
    print("GEMINI CONNECTION FAILED")
    print("No model completed the test successfully.")
    raise SystemExit(1)

client.close()
