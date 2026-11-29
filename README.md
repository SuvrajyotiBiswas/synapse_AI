# SYNAPSE

Connecting the Unconnected.

## Basic application

This version contains a React frontend and FastAPI
backend without AI models or datasets.

### Backend

From the backend directory:

    python -m pip install -r requirements.txt
    python -m uvicorn app.main:app --port 8000

### Frontend

From the frontend directory:

    npm ci
    npm run dev

Open http://localhost:5173.

See VERSION.md for the current development milestone.
