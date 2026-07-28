# Movie Intelligence Agent 🎬

A next-generation AI-powered movie discovery platform that proactively learns your nuanced interests and sends you personalized push notifications for upcoming movies that perfectly match your taste.

Unlike traditional recommendation engines that rely on static genre tags (e.g., "Action" or "Sci-Fi"), this agent uses **Semantic Vector Search** and **LLM Reasoning** to deeply understand *why* you like what you like, matching the subtext of your interests to the subtext of a movie's plot.

---

## 🎯 Use Case

**The Problem:**
You love hyper-specific tropes or themes in movies (e.g., "Gritty Cold War spy thrillers", "A24-style slow-burn horror", or "Movies where the villain is actually right"). Traditional movie apps cannot recommend movies based on abstract concepts.

**The Solution:**
1. **Express your niche:** Simply type your exact, nuanced interest in natural language.
2. **Autonomous Scanning:** The background agent continually ingests new and upcoming movies.
3. **Semantic Matching:** It vectorizes both your interest and the movie plots, finding hidden conceptual matches using Pinecone vector databases.
4. **AI Reasoning:** When a high-confidence match is found, Gemini evaluates the plot to confirm it truly fits your hyper-specific criteria.
5. **Proactive Alerts:** If Gemini approves, you instantly receive a native OS push notification explaining exactly *why* this movie is perfect for you.

---

## 🏗️ Architecture & Tech Stack

This project is structured as a **Monorepo**, containing both the interactive user interface and the autonomous background agent.

### Frontend (`/frontend`)
The user-facing dashboard where users input their interests and opt-in to push notifications.
- **Framework:** Next.js (App Router) + React
- **Styling:** Tailwind CSS (Modern, dark-mode first design)
- **Notifications:** Firebase Cloud Messaging (FCM) + Service Workers for background delivery
- **Deployment:** Vercel

### Backend (`/backend`)
The autonomous brain of the operation that manages data ingestion, AI evaluation, and vector storage.
- **Framework:** Python + FastAPI
- **Vector Database:** Pinecone (Stores 768-dimensional embeddings of movie plots and user interests)
- **Relational Database:** Supabase (PostgreSQL for user profiles, raw movie metadata, and FCM tokens)
- **AI Models:** Google Gemini (`gemini-flash-latest` for plot reasoning, `gemini-embedding-2` for semantic vectors)
- **Data Source:** TMDB API (The Movie Database)
- **Deployment:** Render (via `render.yaml`)

---

## 🚀 Getting Started Locally

### Prerequisites
- Python 3.10+
- Node.js 18+
- API Keys for: TMDB, Supabase, Pinecone, Google Gemini, and Firebase.

### 1. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
Create a `.env` file in the `/backend` directory using `.env.example` as a template, and place your `service-account.json` (Firebase Admin SDK credentials) in the `/backend` folder.

Run the FastAPI server:
```bash
uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
```
Create a `.env.local` file in the `/frontend` directory with your Firebase public configuration variables.

Run the Next.js development server:
```bash
npm run dev
```

### 3. Usage
1. Open `http://localhost:3000` in your browser.
2. Allow push notifications when prompted.
3. Add a niche interest (e.g., "Time travel mechanics that actually make sense").
4. Click **Run Discovery** to trigger the AI agent pipeline.

---

## 📦 Deployment

This monorepo is designed to be easily deployed to the cloud:
1. **Frontend:** Connect this GitHub repository to **Vercel** and set the Root Directory to `frontend`.
2. **Backend:** Connect this GitHub repository to **Render** as a Web Service. Render will automatically detect the `render.yaml` file at the root and deploy the FastAPI server.
