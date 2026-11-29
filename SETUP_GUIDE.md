# SYNAPSE - Local Deployment Guide

## 1. Prerequisites

Install the following:

- Python 3.12 (64-bit)
- Node.js 24
- Git
- Git LFS
- Visual Studio Code (optional)
- Recommended RAM: 16 GB
- Recommended free storage: 20 GB

An NVIDIA GPU is not mandatory.

## 2. Clone the complete repository

Accept the repository collaborator invitation.
Install Git and Git LFS before proceeding.

```powershell
git lfs install
git clone https://github.com/SuvrajyotiBiswas/SYNAPSE.git
cd SYNAPSE
git lfs pull
```

The complete project download is approximately 2.4 GiB.

## 3. Verify the AI artifacts

No separate artifact ZIP is required.

```powershell
git lfs ls-files
git lfs fsck
```

Verify these folders exist:

- backend/data/raw
- backend/data/processed
- backend/models
- backend/indexes

Do not retrain models or rebuild indexes.

## 4. Create the Python environment

From the project root:

```powershell
py -3.12 -m venv backend/.venv-ai
```

## 5. Install backend dependencies

```powershell
.\backend\.venv-ai\Scripts\python.exe -m pip install --upgrade pip

.\backend\.venv-ai\Scripts\python.exe -m pip install `
    torch==2.14.1+cpu `
    --index-url https://download.pytorch.org/whl/cpu

.\backend\.venv-ai\Scripts\python.exe -m pip install `
    -r backend/requirements-ai.txt

.\backend\.venv-ai\Scripts\python.exe -m pip check
```

## 6. Configure the Multi-Provider AI Engine

The active AI configuration is backend/.env.

Create it only if it does not already exist:

```powershell
if (-not (Test-Path backend/.env)) {
    Copy-Item backend/.env.example backend/.env
}

notepad backend/.env
```

Never commit or share your private .env file.

You do not need to configure every provider.

### 6.1 Google Gemini

Enter your own API key in GEMINI_API_KEY.

Use a verified free-tier project without paid billing.

Configured model order:

- gemini-3.6-flash
- gemini-3.8-flash
- gemini-3.5-flash-lite

### 6.2 Groq

Enter your own GROQ_API_KEY.

After confirming free-tier access, set:

```env
GROQ_FREE_TIER_CONFIRMED=true
```

Configured model order:

- openai/gpt-oss-120b
- openai/gpt-oss-20b

### 6.3 OpenRouter

Enter your own OPENROUTER_API_KEY.

After confirming free-model access, set:

```env
OPENROUTER_FREE_TIER_CONFIRMED=true
```

Configured model order:

- nvidia/nemotron-3.5-super-vl:free
- baidu/ernie-5.5-flash-preview:free

The backend checks free-model pricing before generation.
Free-tier limits and availability may change.

### 6.4 Optional Local Ollama

Install Ollama from https://ollama.com/download.

Download the supported local model:

```powershell
ollama pull qwen3:4b
ollama list
```

Ensure the Ollama service is running.

Then configure backend/.env:

```env
OLLAMA_ENABLED=true
OLLAMA_MODEL=qwen3:4b
OLLAMA_CONTEXT_LENGTH=4096
OLLAMA_TIMEOUT=180
```

A compatible GPU improves local generation performance.
CPU generation may be slower.

Leave OLLAMA_ENABLED=false if Ollama is not installed.

### 6.5 Automatic Offline Fallback

SYNAPSE attempts the configured providers in this order:

1. Google Gemini
2. Groq
3. OpenRouter
4. Local Ollama
5. Deterministic retrieval-based research outline

If no generative provider is available, the standard and
experimental innovation endpoints automatically return
a retrieval-based research outline.

Offline outlines are not AI-generated inventions and
are not saved as AI-generated discoveries.

Idea fusion, simulation and reverse innovation require
an available generative AI provider.

The router includes response validation, timeout budgets
and temporary provider/model cooldowns.

Provider configuration does not guarantee live availability
or sufficient API quota.

## 7. Install frontend dependencies

```powershell
npm --prefix frontend ci
```

## 8. Start SYNAPSE

From the project root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\start_synapse.ps1"
```

## 9. Open the application

Frontend:
http://127.0.0.1:5173/app

Backend health:
http://127.0.0.1:8000/api/health

Backend API documentation:
http://127.0.0.1:8000/docs

## 10. Available features

- AI-powered innovation generation
- Integrated mechanism retrieval
- Experimental 65-mechanism retrieval
- Experimental 400K knowledge search
- Knowledge graph connections
- Research library using OpenAlex
- Automatic and manual offline research outline generation
- Eight-model multi-provider AI routing
- Optional local AI generation
- What-if simulation and reverse innovation
- Saved discoveries
- Idea fusion

## 11. Important notes

- No model retraining is required.
- Keep the AI artifacts in their original folders.
- AI availability depends on provider access, quota and service status.
- Free-tier access must be confirmed before enabling cloud providers.
- The dashboard reports configured models, not live availability.
- Generation can take several minutes when providers fail over.
- Generated innovations require scientific validation.
- Synthetic records are not verified scientific evidence.
- Never upload private API keys or local discovery history.
- Approved AI artifacts are managed through Git LFS.
- Avoid unnecessary large-file updates and downloads.

## 12. Restarting the application

Whenever you want to open SYNAPSE again, navigate to
the project root and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\start_synapse.ps1"
```


## 13. Restarting after configuration or code changes

The startup launcher preserves already-running servers.

After changing backend code or backend/.env, stop the
existing SYNAPSE backend using Ctrl+C in its server terminal.

Then run the startup launcher again.

Do not terminate unrelated processes occupying the ports.

## 14. AI provider troubleshooting

Open:

http://127.0.0.1:8000/api/health

Check ai_providers for configuration status.

If cloud providers fail, SYNAPSE can try local Ollama
when enabled and available.

If all generative providers are unavailable, the innovation
endpoints can return a retrieval-based offline outline.

An offline outline is not scientifically validated evidence.
