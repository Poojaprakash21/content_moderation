# CivicPulse: Production-Grade Content Moderation Backend

A scalable, local-first multi-modal content moderation service with a built-in moderator dashboard. It combines rule-based heuristics and AI models (HuggingFace + Groq) to moderate text, images, and videos.

## Features

- **Multi-Modal**: Supports Text, Image (JPG/PNG/WEBP), and Video (MP4/AVI).
- **Production Pipeline**:
  - **Rule-Based (Layer 1)**: Deterministic checks (banned words, perceptual hashes, spam).
  - **AI-Based (Layer 2)**: Deep learning inference (Toxic-BERT, NSFW classifier, YOLOv8).
- **Decision Engine**: Normalizes scores and produces `approved`, `review`, or `rejected` verdicts with detailed `decision_source`.
- **Moderator Dashboard**: High-fidelity React dashboard for internal staff to audit uploads, inspect traces, and monitor system health.
- **Traceability**: Saves full JSON audit logs for every request.

## Setup & Running

### 1. Prerequisites
- Python 3.10+
- Node.js 18+
- [ffmpeg](https://ffmpeg.org/download.html) (for video processing)

### 2. Backend Setup
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python database.py
python generate_assets.py
uvicorn app:app --port 8000
```

### 3. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) to access the dashboard.

## API Specification

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | System health check |
| `GET` | `/stats` | Moderation statistics (counts, rejection rate) |
| `POST` | `/moderate/text` | Moderate text content |
| `POST` | `/moderate/image` | Moderate image file |
| `POST` | `/moderate/video` | Moderate video file |
| `GET` | `/uploads` | List recent moderation events |
| `GET` | `/trace/{id}` | Fetch full audit JSON trace |

## Environment Configuration
Create a `.env` file in the root:
```ini
GROQ_API_KEY="your_groq_key"
HF_TOKEN="your_huggingface_token"
```
