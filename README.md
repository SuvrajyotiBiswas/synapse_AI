# SYNAPSE - Connecting the Unconnected

AI-powered interdisciplinary scientific innovation
and research exploration platform.

## Features

- SentenceTransformer semantic retrieval
- Trained relevance classifiers
- Experimental 65-mechanism retrieval
- Experimental 400K knowledge search
- Interactive knowledge graph
- OpenAlex research library
- Gemini, Groq, OpenRouter and Ollama integration
- Automatic and manual offline research outlines
- Idea fusion
- What-if simulation
- Reverse innovation
- Saved discoveries

## Included Artifacts

- 12 raw datasets containing 600,000 records
- Processed datasets
- Trained models
- NumPy embeddings
- FAISS indexes
- SQLite knowledge database
- Training and evaluation scripts
- Evaluation results

Large artifacts are managed through Git LFS.

## Installation

Install Git, Git LFS, Python 3.12 and Node.js 24.

```powershell
git lfs install
git clone https://github.com/SuvrajyotiBiswas/SYNAPSE.git
cd SYNAPSE
git lfs pull
```

Follow [SETUP_GUIDE.md](SETUP_GUIDE.md).

No separate artifact ZIP or model retraining is required.

## Start SYNAPSE

After completing the setup guide:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\start_synapse.ps1"
```

Frontend: http://127.0.0.1:5173/app

Backend health: http://127.0.0.1:8000/api/health

API documentation: http://127.0.0.1:8000/docs

## Architecture

- backend/api: Active AI backend
- backend/app: Earlier application architecture
- backend/data: Raw and processed datasets
- backend/models: Trained models
- backend/indexes: Retrieval indexes
- backend/scripts: Training and evaluation
- frontend: React application

## Security and Limitations

Configure private API keys locally in backend/.env.
Never commit private credentials.

Generated innovations require scientific validation.
Synthetic records are not verified scientific evidence.
Similarity scores are not scientific confidence.
Dataset size is not supervised training sample count.
Scientific novelty requires independent review.
Provider availability depends on access and quota.


## SYNAPSE V3

SYNAPSE is an interdisciplinary AI research and innovation
assistant designed for researchers, students and innovators.

### Operating Modes

- Smart Mode: Automatic intent classification and general AI assistance.
- Research Mode: Scientific publication retrieval and AI-assisted research analysis.
- Innovation Mode: Cross-domain mechanism retrieval and bio-inspired innovation.
- Offline Mode: Retrieval-based innovation without generative AI.

### Advanced Research Features

- OpenAlex publication retrieval with Crossref fallback.
- Literature summaries.
- Potential research gap identification.
- Untested research hypothesis generation.
- Experimental planning.
- Scientific paper comparison.
- Reference-linked analysis and publication metadata.

### Innovation Features

- Standard and hybrid scientific mechanism retrieval.
- Mechanism relevance ranking and explainability.
- Preliminary literature-based novelty assessment.
- Competing innovation proposals.
- Implementation roadmaps.
- Retrieval method comparison.

### Conversation and Productivity Features

- Contextual general AI conversations.
- Browser-local conversation history.
- Saved response restoration.
- Response copying and regeneration.
- Markdown and text exports.
- Mathematical equation rendering.
- Real-time processing progress.

### AI Provider Architecture

SYNAPSE supports automatic provider fallback through
configured Gemini, Groq, OpenRouter and local Ollama models.

Provider availability depends on configuration, quotas,
network connectivity and local hardware resources.

### Running SYNAPSE

From the project root on Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\start_synapse.ps1"
```

Frontend: http://localhost:5173/app/discover

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### V3 Functional Testing

The following six functional test categories passed during
local user testing:

- Smart Mode
- Conversation memory
- Advanced Research Mode
- Innovation Mode
- Offline Mode
- Productivity tools

### Limitations

- AI-generated scientific proposals require independent validation.
- Publication analysis uses available abstract excerpts, not full-text reviews.
- Reference IDs do not guarantee factual correctness.
- Synthetic dataset records are not verified scientific evidence.
- Similarity scores are not scientific confidence scores.
- Conversation history is browser-local and not encrypted by SYNAPSE.
- Free AI provider availability and quotas are not guaranteed.
- Dependency security review is required before public deployment.

