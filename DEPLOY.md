# LexGuard — Google Cloud Deployment Guide

## Prerequisites (install once)

```bash
# 1. Install Google Cloud CLI
# Download from: https://cloud.google.com/sdk/docs/install
# Then run:
gcloud init

# 2. Install Firebase CLI
npm install -g firebase-tools

# 3. Login to both
gcloud auth login
firebase login
```

---

## Step 1 — Create Google Cloud Project

```bash
# Create project (or use existing)
gcloud projects create lexguard-ai --name="LexGuard AI"

# Set it as default
gcloud config set project lexguard-ai

# Enable billing (required for Cloud Run)
# Go to: https://console.cloud.google.com/billing

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

---

## Step 2 — Deploy Backend to Cloud Run

```bash
# Navigate to the backend folder
cd backend

# Deploy directly from source (Cloud Build handles the Docker build)
gcloud run deploy lexguard-api \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --timeout 300s \
  --set-env-vars "GEMINI_API_KEY=YOUR_GEMINI_API_KEY,GROQ_API_KEY=YOUR_GROQ_API_KEY"
```

> After deploy, **copy the Service URL** shown at the end — it will look like:
> `https://lexguard-api-xxxxxxxxxx-uc.a.run.app`

---

## Step 3 — Update Frontend with Cloud Run URL

Open `frontend/.env.production` and replace the placeholder URL:

```
VITE_API_URL=https://lexguard-api-xxxxxxxxxx-uc.a.run.app
```

> Replace `xxxxxxxxxx` with your actual Cloud Run URL from Step 2.

---

## Step 4 — Build & Deploy Frontend to Firebase Hosting

```bash
# Navigate to frontend folder
cd ../frontend

# Build the production bundle
npm run build

# Link Firebase project (only needed once)
firebase use --add
# Select your project: lexguard-ai
# Give it an alias: default

# Deploy to Firebase Hosting
firebase deploy --only hosting
```

> Your app will be live at:
> `https://lexguard-ai.web.app`

---

## Budget Estimate (with $5 credits)

| Service | Cost | Notes |
|---|---|---|
| Cloud Run | ~$0.00 | Scales to zero when idle, 2M free requests/month |
| Firebase Hosting | Free | 10 GB storage, 360 MB/day transfer |
| Groq API | Free | Free tier is very generous |
| Gemini API | Free | Free tier available |
| **Total** | **~$0** | Well within $5 budget |

Cloud Run only charges when actively processing a request. For a hackathon demo, your $5 credit will last months.

---

## Quick Re-deploy Commands (after code changes)

```bash
# Re-deploy backend
cd backend
gcloud run deploy lexguard-api --source . --region us-central1

# Re-deploy frontend
cd frontend
npm run build
firebase deploy --only hosting
```

---

## Verify Deployment

1. Open your Firebase URL: `https://lexguard-ai.web.app`
2. Upload a test contract
3. Check backend logs: `gcloud run logs read --service=lexguard-api --region=us-central1`
