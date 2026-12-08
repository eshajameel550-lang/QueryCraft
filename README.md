# QueryCraft — FrameCraft Studio AI FAQ Agent

QueryCraft is a dedicated AI FAQ assistant built for **FrameCraft Studio**, a creative photography, cinematic videography, and social reels production studio. It answers client inquiries about studio identity, contact channels, Lahore office location, creative team structure, male and female photography/videography crew availability, starting package pricing, delivery timelines, and booking workflows.

## Core Capabilities & Features

- **Studio Knowledge Base (`backend/data/faqs.json`):** Structured FAQ entries covering FrameCraft Studio services, team, starting prices, delivery timelines, RAW file policy, and reach-out options.
- **Hybrid NLP Retrieval Engine (`backend/app/matcher.py`):** Uses TF-IDF vectorization (`word` + `char_wb` n-grams) with cosine similarity, keyword overlap scoring, and clean fallback handling when a query falls outside studio FAQs.
- **Text Preprocessing & Schemas (`backend/app/preprocess.py`, `backend/app/schemas.py`):** Cleans and normalizes incoming queries while enforcing typed request/response models via Pydantic.
- **FastAPI Backend (`backend/app/main.py`):** Serves the frontend web app along with `/api/health` and `/api/chat` API endpoints.
- **Photography & Videography Studio Interface (`frontend/`):** Responsive agent workspace featuring a left topic sidebar, quick prompt chips, studio visual styling, and a live chat feed.

## Tech Stack

- **Backend Framework:** Python, FastAPI, Uvicorn, Pydantic
- **NLP & Similarity:** scikit-learn (`TfidfVectorizer`, `cosine_similarity`), NumPy
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Version Control & Hosting:** GitHub, Vercel

## Project Structure

QueryCraft/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── matcher.py
│   │   ├── preprocess.py
│   │   └── schemas.py
│   └── data/
│       └── faqs.json
├── frontend/
│   ├── assets/
│   │   ├── icon.png
│   │   └── logo.png
│   ├── index.html
│   ├── script.js
│   └── style.css
├── .gitignore
├── requirements.txt
├── vercel.json
└── README.md

## Local Setup & Execution

1. **Install dependencies:**
   pip install -r requirements.txt

2. **Start the FastAPI server from the project root:**
   python -m uvicorn backend.app.main:app --reload

3. **Open in browser:**
   Visit `http://127.0.0.1:8000/` and test questions via the input box, quick chips, or sidebar topics.

## API Endpoints

- `GET /` — Serves the QueryCraft web interface.
- `GET /api/health` — Returns service status and loaded FAQ count.
- `POST /api/chat` — Accepts `{"message": "..."}` and returns the matched FAQ answer, category, confidence score, and fallback status.

## Deployment (GitHub & Vercel)

- **Repository:** Pushed to GitHub under **QueryCraft**.
- **Hosting:** Deployed on Vercel using `vercel.json` routing to `backend/app/main.py`.
- **Live URL:** `[Add your live Vercel URL here]`