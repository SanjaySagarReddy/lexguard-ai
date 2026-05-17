# LexGuard — Complete Build Guide
### AI Rights & Contract Intelligence System
**Hackathon Build Manual · Google Cloud + Gemini API**

---

## 1. Elevator Pitch (for your presentation)

> *"LexGuard is an AI-powered contract intelligence platform that reads legal documents the way a lawyer would — identifying exploitative clauses, quantifying risks, and translating legalese into plain English — before you sign anything."*

**The hook**: Most people sign contracts they don't understand. LexGuard changes that.

---

## 2. Tech Stack (all Google, all on your credits)

| Layer | Service | Why |
|---|---|---|
| Frontend | Firebase Hosting + React | Free tier, fast CDN, instant deploy |
| Auth | Firebase Auth (Google Sign-In) | One-click login, JWT tokens |
| File upload | Firebase Storage | PDF/DOCX upload, secure access |
| Backend API | Cloud Run (Python / FastAPI) | Serverless, scales to zero, pay-per-use |
| Primary AI | Gemini 1.5 Pro via Gemini API | Best-in-class long-context (1M tokens) |
| OCR / Parsing | Google Document AI | Scanned doc support, layout extraction |
| Embeddings | Vertex AI `text-embedding-004` | Semantic clause search |
| Vector store | Firestore (native vector search) | No extra infra needed |
| Document DB | Firestore | Real-time results, user history |
| Object store | Cloud Storage | Raw files + generated PDF reports |
| PDF generation | Cloud Run + WeasyPrint | Export risk reports as PDF |

**Estimated credit burn**: ~$2–5/day during development. Well within budget.

---

## 3. Full Project File Structure

```
lexguard/
├── frontend/                    # React app
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Landing.jsx      # Homepage
│   │   │   ├── Upload.jsx       # Document upload
│   │   │   ├── Analysis.jsx     # Live analysis progress
│   │   │   ├── Dashboard.jsx    # Risk report dashboard
│   │   │   ├── Clauses.jsx      # Clause-by-clause view
│   │   │   ├── Compare.jsx      # Contract comparison
│   │   │   └── History.jsx      # Past analyses
│   │   ├── components/
│   │   │   ├── RiskMeter.jsx
│   │   │   ├── ClauseCard.jsx
│   │   │   ├── CategoryBadge.jsx
│   │   │   ├── NegotiationTip.jsx
│   │   │   └── ExportButton.jsx
│   │   └── firebase.js
│   └── package.json
│
├── backend/                     # FastAPI on Cloud Run
│   ├── main.py                  # API routes
│   ├── services/
│   │   ├── parser.py            # Document AI + PyMuPDF
│   │   ├── extractor.py         # Gemini clause extraction
│   │   ├── scorer.py            # Risk scoring logic
│   │   ├── embedder.py          # Vertex AI embeddings
│   │   ├── comparator.py        # Clause vs. standard benchmarks
│   │   └── reporter.py          # PDF report generation
│   ├── models/
│   │   ├── clause.py
│   │   └── report.py
│   ├── Dockerfile
│   └── requirements.txt
│
└── firestore/
    └── firestore.rules
```

---

## 4. The Master Prompt (Copy-paste into Gemini API)

This is your core prompt. Use it in your backend `extractor.py`.

```python
SYSTEM_PROMPT = """
You are LexGuard, an expert AI legal analyst specializing in contract risk assessment.
You analyze legal documents from the perspective of the INDIVIDUAL OR SMALLER PARTY 
signing the agreement — not the corporation drafting it.

Your job is to:
1. Extract every meaningful clause from the document
2. Classify each clause into categories
3. Assess risk severity with precise reasoning
4. Explain implications in plain English for a non-lawyer
5. Suggest negotiation angles where appropriate

You ALWAYS respond in valid JSON matching the schema provided.
You NEVER give legally binding advice — you provide awareness and education.
You reason step by step before assigning risk scores.
"""

EXTRACTION_PROMPT = """
Analyze the following legal document and extract all meaningful clauses.

For EACH clause, provide:
{
  "clause_id": "unique identifier",
  "title": "short human-readable title (5 words max)",
  "original_text": "verbatim text from document",
  "plain_english": "what this actually means for the signer, in 1-3 sentences",
  "category": one of ["intellectual_property", "non_compete", "liability", "termination", 
                       "payment", "privacy_data", "arbitration", "renewal_auto", 
                       "indemnification", "confidentiality", "governing_law", "other"],
  "risk_level": one of ["critical", "high", "medium", "low", "neutral"],
  "risk_score": integer 0-100,
  "risk_reasoning": "step-by-step explanation of why this is risky",
  "red_flags": ["specific concerning phrases or conditions"],
  "affected_rights": ["what rights or freedoms this impacts"],
  "negotiation_tips": ["concrete suggestions to negotiate or modify this clause"],
  "industry_standard": "is this clause typical, aggressive, or unusually restrictive for this type of contract?",
  "scenario_consequences": "real-world example of what could happen if this clause is enforced as written"
}

Also provide a document-level summary:
{
  "document_type": "what kind of contract this is",
  "overall_risk_score": 0-100,
  "overall_risk_level": "critical/high/medium/low",
  "executive_summary": "2-3 sentence plain English summary of the biggest concerns",
  "top_3_concerns": ["most important risks in priority order"],
  "signing_recommendation": "SIGN_AS_IS | NEGOTIATE_FIRST | DO_NOT_SIGN",
  "signing_reasoning": "why you recommend the above"
}

Document text:
{document_text}

Respond ONLY with valid JSON. No preamble, no markdown, no explanation outside the JSON.
"""
```

---

## 5. Backend — Cloud Run API (FastAPI)

### `main.py`
```python
from fastapi import FastAPI, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import uuid, asyncio

app = FastAPI(title="LexGuard API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.post("/analyze")
async def analyze_document(file: UploadFile, background_tasks: BackgroundTasks):
    """Accept upload, return job_id immediately, process in background"""
    job_id = str(uuid.uuid4())
    content = await file.read()
    background_tasks.add_task(process_document, job_id, content, file.filename)
    return {"job_id": job_id, "status": "processing"}

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    """Poll for analysis progress"""
    # fetch from Firestore
    doc = firestore_client.collection("jobs").document(job_id).get()
    return doc.to_dict()

@app.get("/report/{job_id}")
async def get_report(job_id: str):
    """Get completed analysis"""
    # fetch from Firestore
    pass

@app.post("/compare")
async def compare_contracts(job_id_1: str, job_id_2: str):
    """Compare two analyzed contracts"""
    pass

@app.get("/search-clauses")
async def semantic_search(query: str, category: str = None):
    """Search clause database semantically"""
    pass
```

### `services/parser.py`
```python
import google.cloud.documentai as documentai
import fitz  # PyMuPDF for text PDFs

def parse_document(content: bytes, filename: str) -> str:
    """
    Smart parser: tries text extraction first (fast),
    falls back to Document AI OCR for scanned docs
    """
    if filename.lower().endswith('.pdf'):
        # Try direct text extraction
        doc = fitz.open(stream=content, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        
        if len(text.strip()) > 100:  # Has readable text
            return text
        else:
            # Scanned PDF — use Document AI OCR
            return ocr_with_document_ai(content)
    
    elif filename.lower().endswith('.docx'):
        from docx import Document
        import io
        doc = Document(io.BytesIO(content))
        return "\n".join([p.text for p in doc.paragraphs])

def ocr_with_document_ai(content: bytes) -> str:
    client = documentai.DocumentProcessorServiceClient()
    # Use your Document AI processor ID
    processor_name = "projects/{PROJECT}/locations/us/processors/{PROCESSOR_ID}"
    request = documentai.ProcessRequest(
        name=processor_name,
        raw_document=documentai.RawDocument(content=content, mime_type="application/pdf")
    )
    result = client.process_document(request=request)
    return result.document.text
```

### `services/extractor.py`
```python
import google.generativeai as genai
import json

genai.configure(api_key="YOUR_GEMINI_API_KEY")

def extract_clauses(document_text: str) -> dict:
    model = genai.GenerativeModel(
        model_name="gemini-1.5-pro",
        system_instruction=SYSTEM_PROMPT,
        generation_config=genai.GenerationConfig(
            temperature=0.1,          # Low temp for consistent analysis
            response_mime_type="application/json"
        )
    )
    
    # For very long documents, chunk and merge
    if len(document_text) > 100000:
        return extract_chunked(model, document_text)
    
    response = model.generate_content(
        EXTRACTION_PROMPT.format(document_text=document_text)
    )
    
    return json.loads(response.text)

def extract_chunked(model, text: str) -> dict:
    """Split long docs into chunks, analyze each, merge results"""
    chunk_size = 80000
    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
    all_clauses = []
    
    for i, chunk in enumerate(chunks):
        prompt = f"[Part {i+1} of {len(chunks)}]\n\n" + EXTRACTION_PROMPT.format(document_text=chunk)
        response = model.generate_content(prompt)
        result = json.loads(response.text)
        all_clauses.extend(result.get("clauses", []))
    
    # Final synthesis pass — get overall summary from all clauses
    synthesis_prompt = f"""
    Given these {len(all_clauses)} extracted clauses from a legal document,
    provide the document-level summary JSON only (no individual clauses):
    {json.dumps(all_clauses[:10])}  # Sample for context
    """
    summary_response = model.generate_content(synthesis_prompt)
    summary = json.loads(summary_response.text)
    
    return {"clauses": all_clauses, "summary": summary}
```

### `services/scorer.py`
```python
def compute_risk_score(clauses: list) -> dict:
    """
    Weighted risk scoring system.
    Different clause categories carry different weight multipliers.
    """
    CATEGORY_WEIGHTS = {
        "intellectual_property": 1.4,   # Very high impact
        "non_compete": 1.3,
        "arbitration": 1.2,
        "liability": 1.2,
        "termination": 1.1,
        "indemnification": 1.1,
        "privacy_data": 1.0,
        "payment": 0.9,
        "confidentiality": 0.8,
        "renewal_auto": 0.7,
        "governing_law": 0.6,
        "other": 0.5
    }
    
    RISK_LEVEL_SCORES = {
        "critical": 90,
        "high": 70,
        "medium": 45,
        "low": 20,
        "neutral": 0
    }
    
    if not clauses:
        return {"overall_score": 0, "breakdown": {}}
    
    weighted_scores = []
    category_breakdown = {}
    
    for clause in clauses:
        weight = CATEGORY_WEIGHTS.get(clause["category"], 0.5)
        score = clause.get("risk_score", RISK_LEVEL_SCORES.get(clause["risk_level"], 0))
        weighted_scores.append(score * weight)
        
        cat = clause["category"]
        if cat not in category_breakdown:
            category_breakdown[cat] = []
        category_breakdown[cat].append(score)
    
    overall = min(100, sum(weighted_scores) / len(weighted_scores))
    
    return {
        "overall_score": round(overall),
        "overall_level": score_to_level(overall),
        "category_breakdown": {
            cat: round(sum(scores) / len(scores))
            for cat, scores in category_breakdown.items()
        }
    }

def score_to_level(score: float) -> str:
    if score >= 75: return "critical"
    if score >= 55: return "high"
    if score >= 35: return "medium"
    if score >= 15: return "low"
    return "neutral"
```

---

## 6. Frontend UI/UX — The Design Vision

### Design Language
**Theme**: Dark, premium, "legal intelligence" aesthetic  
- Background: `#0a0a0f` (near black)  
- Cards: `#111118` with `1px solid #1e1e2e`  
- Accent: Electric indigo `#6366f1` + Amber `#f59e0b` for risk warnings  
- Font: `'DM Sans'` for UI + `'DM Serif Display'` for headings  
- Feel: Like a Bloomberg terminal met a legal startup

### Page 1 — Landing Page (`/`)

```
┌──────────────────────────────────────────────────────┐
│  LexGuard ◆  [Sign In]                              │
│                                                      │
│  ┌────────────────────────────────────────────────┐  │
│  │                                                │  │
│  │   KNOW WHAT YOU'RE SIGNING                    │  │
│  │   AI-Powered Contract Intelligence            │  │
│  │                                                │  │
│  │   [Upload a Contract  →]                      │  │
│  │                                                │  │
│  │   ──────────────────────────────              │  │
│  │   PDF · DOCX · Scanned docs supported         │  │
│  │                                                │  │
│  └────────────────────────────────────────────────┘  │
│                                                      │
│   ◆ Employment  ◆ Freelance  ◆ SaaS ToS             │
│   ◆ Rental      ◆ NDA       ◆ Privacy Policy        │
│                                                      │
│   [DEMO: Try with a sample employment contract]      │
│                                                      │
│  ──────────────────────────────────────────────────  │
│  STATS BAR: 10,000 contracts analyzed · 47 avg risk │
│             clauses identified · 3.2s avg analysis   │
└──────────────────────────────────────────────────────┘
```

**Key design choice**: Animated number counter on stats. Hero has a subtle animated "scanning" effect — horizontal light beam slowly moving across a blurred contract background image.

---

### Page 2 — Upload (`/upload`)

```
┌──────────────────────────────────────────────────────┐
│  ← Back   Upload Contract                           │
│                                                      │
│  ┌────────────────────────────────────────────────┐  │
│  │                                                │  │
│  │         ↑                                     │  │
│  │    Drop your contract here                    │  │
│  │    or click to browse                         │  │
│  │                                               │  │
│  │    PDF · DOCX · PNG · JPG (OCR supported)     │  │
│  │                                               │  │
│  └────────────────────────────────────────────────┘  │
│                                                      │
│  Contract type (helps AI context):                   │
│  [Employment] [Freelance] [SaaS] [NDA] [Rental] [?] │
│                                                      │
│  Analyzing perspective:                              │
│  [● As an employee / contractor]                     │
│  [  As a business / client]                          │
│                                                      │
│  ☑ Enable scenario simulation                        │
│  ☑ Generate negotiation tips                         │
│  ☑ Compare against industry standard                 │
│                                                      │
│  [Analyze Contract  →]                               │
└──────────────────────────────────────────────────────┘
```

---

### Page 3 — Analysis Live Progress (`/analysis/:jobId`)

This page is shown WHILE the backend processes. Use Firestore real-time updates.

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│   Analyzing your contract...                         │
│                                                      │
│   ████████████░░░░░░░░  62%                         │
│                                                      │
│   ✓  Document parsed (2.1s)                         │
│   ✓  Text extracted — 4,823 words                   │
│   ✓  12 clauses identified                          │
│   ◌  Risk scoring in progress...                    │
│   ○  Generating plain English explanations          │
│   ○  Building negotiation recommendations           │
│                                                      │
│   [Live clause preview as they're found:]            │
│   ┌──────────────────────────────────────────────┐  │
│   │ 🔴 HIGH RISK — Non-compete clause detected   │  │
│   │ "Employee agrees not to work for any         │  │
│   │  competing business for 24 months..."        │  │
│   └──────────────────────────────────────────────┘  │
│                                                      │
└──────────────────────────────────────────────────────┘
```

**Key UX**: Stream clause cards in as Gemini returns them. Don't wait for full completion. Use SSE or Firestore real-time listeners.

---

### Page 4 — Risk Dashboard (`/dashboard/:jobId`) ⭐ MAIN PAGE

This is the showstopper. Design it to impress judges.

```
┌──────────────────────────────────────────────────────────────────┐
│  LexGuard  ◆  Employment Contract · ACME Corp                   │
│            Analyzed 2 min ago · [Export PDF] [Share]             │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────┐  ┌────────────────────────────────────┐ │
│  │                     │  │  RISK BREAKDOWN                    │ │
│  │   OVERALL RISK      │  │  ──────────────────────────────    │ │
│  │                     │  │  IP Transfer        ████████ 82   │ │
│  │       74            │  │  Non-compete        ███████  74   │ │
│  │      HIGH           │  │  Arbitration        █████    58   │ │
│  │                     │  │  Termination        ████     45   │ │
│  │  Animated           │  │  Payment            ██       22   │ │
│  │  gauge/dial         │  │                                    │ │
│  │                     │  └────────────────────────────────────┘ │
│  │  ⚠ NEGOTIATE FIRST  │                                          │
│  └─────────────────────┘                                          │
│                                                                  │
│  TOP 3 CONCERNS                                                  │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ 🔴 Your IP belongs to them — even on personal time        │   │
│  │    Clause 4.2 assigns ALL intellectual property...        │   │
│  │    [Read full analysis →]                                 │   │
│  └───────────────────────────────────────────────────────────┘   │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ 🔴 2-year non-compete covers "any similar business"        │   │
│  │    This is unusually broad — industry standard is 6mo...  │   │
│  └───────────────────────────────────────────────────────────┘   │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ 🟠 Binding arbitration — you waive the right to sue       │   │
│  │    Disputes must go to arbitration in Delaware...         │   │
│  └───────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ALL 12 CLAUSES                          [Filter ▼] [Sort ▼]    │
│  ─────────────────────────────────────────────────────────────   │
│  [Clause cards grid — see Clause Card design below]              │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

### Clause Card Component

```
┌──────────────────────────────────────────────────────┐
│ ● HIGH           [IP Transfer]      Clause 4.2       │
│                                                      │
│ ORIGINAL                                             │
│ "All inventions, developments, or improvements       │
│  made by Employee during or outside working          │
│  hours shall be the exclusive property of..."        │
│                                                      │
│ WHAT THIS MEANS FOR YOU                              │
│ Everything you create — including personal side      │
│ projects — belongs to the company during your        │
│ employment. Your weekend app? Theirs.                │
│                                                      │
│ INDUSTRY STANDARD   ████░░░░░░  More restrictive     │
│                                                      │
│ ⚡ REAL-WORLD SCENARIO                               │
│ If you build an app on weekends that becomes         │
│ valuable, the company can claim ownership.           │
│                                                      │
│ 💬 NEGOTIATE: Ask to add "except for projects        │
│    unrelated to company business, listed in          │
│    Exhibit A"                                        │
│                                                      │
│ [Copy tip] [Flag] [Expand ↓]                         │
└──────────────────────────────────────────────────────┘
```

---

### Page 5 — Contract Comparison (`/compare`)

```
┌──────────────────────────────────────────────────────────────────┐
│  Compare Contracts                                               │
│                                                                  │
│  ┌──────────────────┐         ┌──────────────────┐              │
│  │  Contract A      │         │  Contract B      │              │
│  │  ACME Corp       │   vs    │  Beta Inc        │              │
│  │  Score: 74 HIGH  │         │  Score: 38 LOW   │              │
│  └──────────────────┘         └──────────────────┘              │
│                                                                  │
│  CLAUSE-BY-CLAUSE DIFF                                           │
│  ─────────────────────────────────────────────────────────────   │
│  Non-compete    │ 🔴 24 months  │  🟡 6 months  │  B Better    │
│  IP Transfer    │ 🔴 All work   │  🟢 Work only  │  B Better    │
│  Arbitration    │ 🔴 Mandatory  │  🟢 Optional   │  B Better    │
│  Vacation       │ 🟢 20 days    │  🟡 15 days    │  A Better    │
│                                                                  │
│  RECOMMENDATION: Contract B is significantly safer.             │
└──────────────────────────────────────────────────────────────────┘
```

---

## 7. Risk Visualization Components (React Code)

### Animated Risk Gauge (SVG-based)
```jsx
// RiskGauge.jsx
import { useEffect, useState } from "react";

export function RiskGauge({ score, level }) {
  const [animatedScore, setAnimatedScore] = useState(0);
  
  useEffect(() => {
    // Animate number counting up
    let start = 0;
    const timer = setInterval(() => {
      start += 2;
      setAnimatedScore(Math.min(start, score));
      if (start >= score) clearInterval(timer);
    }, 20);
    return () => clearInterval(timer);
  }, [score]);

  // SVG arc calculation
  const angle = (score / 100) * 180 - 90; // -90 to +90 degrees
  const colors = {
    critical: "#ef4444",
    high: "#f59e0b",
    medium: "#3b82f6",
    low: "#22c55e",
    neutral: "#6b7280"
  };

  return (
    <div className="risk-gauge">
      <svg viewBox="0 0 200 120" width="200">
        {/* Background arc */}
        <path d="M 20 100 A 80 80 0 0 1 180 100" 
              fill="none" stroke="#1e1e2e" strokeWidth="12" strokeLinecap="round"/>
        {/* Colored arc based on score */}
        <path d="M 20 100 A 80 80 0 0 1 180 100" 
              fill="none" stroke={colors[level]} strokeWidth="12" 
              strokeLinecap="round"
              strokeDasharray={`${(score / 100) * 251} 251`}/>
        {/* Needle */}
        <line x1="100" y1="100" x2="100" y2="30"
              stroke={colors[level]} strokeWidth="3" strokeLinecap="round"
              transform={`rotate(${angle}, 100, 100)`}/>
        {/* Score number */}
        <text x="100" y="90" textAnchor="middle" 
              fontSize="32" fontWeight="700" fill={colors[level]}>
          {animatedScore}
        </text>
        <text x="100" y="110" textAnchor="middle"
              fontSize="11" fill="#6b7280">
          {level.toUpperCase()}
        </text>
      </svg>
    </div>
  );
}
```

### Risk Category Bar Chart
```jsx
// RiskBreakdown.jsx
export function RiskBreakdown({ breakdown }) {
  const CATEGORY_LABELS = {
    intellectual_property: "IP Transfer",
    non_compete: "Non-compete",
    arbitration: "Arbitration",
    liability: "Liability",
    termination: "Termination",
    privacy_data: "Data Privacy",
    payment: "Payment Terms",
    indemnification: "Indemnification"
  };
  
  return (
    <div className="risk-breakdown">
      {Object.entries(breakdown)
        .sort((a, b) => b[1] - a[1])
        .map(([category, score]) => (
          <div key={category} className="breakdown-row">
            <span className="category-label">
              {CATEGORY_LABELS[category] || category}
            </span>
            <div className="bar-container">
              <div 
                className="bar-fill"
                style={{ 
                  width: `${score}%`,
                  backgroundColor: score > 70 ? '#ef4444' : 
                                   score > 50 ? '#f59e0b' : 
                                   score > 30 ? '#3b82f6' : '#22c55e'
                }}
              />
            </div>
            <span className="score-label">{score}</span>
          </div>
        ))}
    </div>
  );
}
```

---

## 8. Multi-Agent Workflow (Advanced Feature — Impress Judges)

Implement this as a "Deep Analysis" mode using multiple sequential Gemini calls:

```python
# services/multi_agent.py

async def deep_analysis_pipeline(document_text: str, job_id: str) -> dict:
    """
    Multi-agent system: 4 specialized agents work sequentially
    """
    
    # Agent 1: Clause Extractor
    update_status(job_id, "agent_1_running", "Extracting clauses...")
    clauses = await run_agent(
        role="Legal Clause Extractor",
        task="Extract and identify all clauses in this document",
        document=document_text
    )
    
    # Agent 2: Risk Assessor  
    update_status(job_id, "agent_2_running", "Assessing risks...")
    risks = await run_agent(
        role="Contract Risk Specialist",
        task="For each clause, assess risk level and explain implications",
        context=clauses
    )
    
    # Agent 3: Industry Comparator
    update_status(job_id, "agent_3_running", "Comparing to industry standards...")
    comparisons = await run_agent(
        role="Legal Industry Expert",
        task="Compare each clause against typical industry standards. Flag anything unusually restrictive.",
        context=risks
    )
    
    # Agent 4: Negotiation Advisor
    update_status(job_id, "agent_4_running", "Generating negotiation strategy...")
    recommendations = await run_agent(
        role="Contract Negotiation Expert",
        task="For each high-risk clause, provide specific negotiation language and fallback positions",
        context=comparisons
    )
    
    return merge_results(clauses, risks, comparisons, recommendations)

async def run_agent(role: str, task: str, document: str = None, context: dict = None) -> dict:
    model = genai.GenerativeModel("gemini-1.5-pro")
    prompt = f"""
    You are a {role}.
    Task: {task}
    
    {"Document: " + document if document else ""}
    {"Context from previous analysis: " + json.dumps(context) if context else ""}
    
    Respond in JSON only.
    """
    response = model.generate_content(prompt)
    return json.loads(response.text)
```

---

## 9. RAG Pipeline (Semantic Clause Search)

Use this to compare clauses against a database of standard/benchmark clauses.

```python
# services/embedder.py
from vertexai.language_models import TextEmbeddingModel
from google.cloud import firestore

def embed_clause(text: str) -> list[float]:
    model = TextEmbeddingModel.from_pretrained("text-embedding-004")
    embeddings = model.get_embeddings([text])
    return embeddings[0].values

def store_clause_embedding(clause_id: str, clause_text: str, metadata: dict):
    db = firestore.Client()
    embedding = embed_clause(clause_text)
    db.collection("clause_embeddings").document(clause_id).set({
        "text": clause_text,
        "embedding": embedding,
        "metadata": metadata
    })

def find_similar_standard_clauses(clause_text: str, top_k: int = 3) -> list:
    """
    Find similar standard/benchmark clauses from our reference database
    Uses Firestore vector search
    """
    db = firestore.Client()
    query_embedding = embed_clause(clause_text)
    
    results = db.collection("standard_clauses").find_nearest(
        vector_field="embedding",
        query_vector=query_embedding,
        distance_measure=firestore.DistanceMeasure.COSINE,
        limit=top_k
    ).get()
    
    return [doc.to_dict() for doc in results]
```

---

## 10. PDF Report Generation

Generate a polished downloadable risk report.

```python
# services/reporter.py
from weasyprint import HTML

def generate_pdf_report(analysis: dict, job_id: str) -> bytes:
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body {{ font-family: 'DM Sans', sans-serif; color: #1a1a2e; }}
        .header {{ background: #6366f1; color: white; padding: 40px; }}
        .risk-badge.critical {{ background: #ef4444; color: white; }}
        .risk-badge.high {{ background: #f59e0b; color: white; }}
        .clause-card {{ border: 1px solid #e2e8f0; border-radius: 8px; margin: 16px 0; padding: 20px; }}
        .score-bar {{ height: 8px; background: #e2e8f0; border-radius: 4px; }}
        .score-fill {{ height: 100%; border-radius: 4px; background: #6366f1; }}
      </style>
    </head>
    <body>
      <div class="header">
        <h1>LexGuard Contract Analysis Report</h1>
        <p>Generated: {datetime.now().strftime('%B %d, %Y')}</p>
        <div class="risk-badge {analysis['summary']['overall_risk_level']}">
          Overall Risk: {analysis['summary']['overall_risk_score']}/100 — {analysis['summary']['overall_risk_level'].upper()}
        </div>
      </div>
      
      <div class="executive-summary">
        <h2>Executive Summary</h2>
        <p>{analysis['summary']['executive_summary']}</p>
        <strong>Recommendation: {analysis['summary']['signing_recommendation']}</strong>
        <p>{analysis['summary']['signing_reasoning']}</p>
      </div>
      
      <div class="clauses">
        <h2>Clause-by-Clause Analysis</h2>
        {"".join([render_clause_html(c) for c in analysis['clauses']])}
      </div>
    </body>
    </html>
    """
    
    pdf_bytes = HTML(string=html_content).write_pdf()
    
    # Upload to Cloud Storage
    storage_client = storage.Client()
    bucket = storage_client.bucket("lexguard-reports")
    blob = bucket.blob(f"reports/{job_id}.pdf")
    blob.upload_from_string(pdf_bytes, content_type="application/pdf")
    
    return blob.public_url

def render_clause_html(clause: dict) -> str:
    return f"""
    <div class="clause-card">
      <div class="clause-header">
        <span class="risk-badge {clause['risk_level']}">{clause['risk_level'].upper()}</span>
        <strong>{clause['title']}</strong>
        <span class="category">{clause['category'].replace('_', ' ').title()}</span>
      </div>
      <blockquote>{clause['original_text'][:300]}...</blockquote>
      <h4>What this means for you:</h4>
      <p>{clause['plain_english']}</p>
      <h4>Red flags:</h4>
      <ul>{"".join([f"<li>{flag}</li>" for flag in clause['red_flags']])}</ul>
      <h4>Negotiation tip:</h4>
      <p>{clause['negotiation_tips'][0] if clause['negotiation_tips'] else 'No specific tip available.'}</p>
    </div>
    """
```

---

## 11. Firebase Setup

### `firebase.js`
```javascript
import { initializeApp } from 'firebase/app';
import { getAuth, GoogleAuthProvider, signInWithPopup } from 'firebase/auth';
import { getStorage } from 'firebase/storage';
import { getFirestore } from 'firebase/firestore';

const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "lexguard.firebaseapp.com",
  projectId: "lexguard",
  storageBucket: "lexguard.appspot.com",
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const storage = getStorage(app);
export const db = getFirestore(app);
export const googleProvider = new GoogleAuthProvider();

// Upload document and trigger analysis
export async function uploadAndAnalyze(file, contractType, options) {
  const user = auth.currentUser;
  const fileRef = storageRef(storage, `contracts/${user.uid}/${Date.now()}_${file.name}`);
  
  // Upload to Firebase Storage
  await uploadBytes(fileRef, file);
  const downloadURL = await getDownloadURL(fileRef);
  
  // Trigger Cloud Run API
  const response = await fetch('https://YOUR_CLOUD_RUN_URL/analyze', {
    method: 'POST',
    headers: { 
      'Authorization': `Bearer ${await user.getIdToken()}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ 
      file_url: downloadURL,
      contract_type: contractType,
      options 
    })
  });
  
  return response.json(); // { job_id }
}
```

### Firestore Real-time Status Listener
```javascript
// In Analysis.jsx
import { doc, onSnapshot } from 'firebase/firestore';

useEffect(() => {
  const unsubscribe = onSnapshot(doc(db, 'jobs', jobId), (snapshot) => {
    const data = snapshot.data();
    setStatus(data.status);
    setProgress(data.progress);
    setClauses(data.clauses_found || []);
    
    if (data.status === 'complete') {
      navigate(`/dashboard/${jobId}`);
    }
  });
  
  return () => unsubscribe();
}, [jobId]);
```

---

## 12. Deployment Commands

```bash
# 1. Deploy backend to Cloud Run
gcloud run deploy lexguard-api \
  --source ./backend \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --timeout 300s \
  --set-env-vars GEMINI_API_KEY=your_key,GCP_PROJECT=your_project

# 2. Deploy frontend to Firebase Hosting
cd frontend
npm run build
firebase deploy --only hosting

# 3. Set up Firestore indexes (for vector search)
gcloud alpha firestore indexes composite create \
  --collection-group=clause_embeddings \
  --field-config=field-path=embedding,vector-config='{"dimension":"768","flat":"{}"}'
```

---

## 13. Demo Script (For Your Presentation)

**Flow to demo to judges:**

1. **Open LexGuard** → Show clean landing page
2. **Upload** a real-looking employment contract PDF (prepare one in advance)
3. **Watch live** → Show the analysis page streaming in clauses in real-time
4. **Risk Dashboard** → Show the gauge animating to 74, the category breakdown, top concerns
5. **Deep-dive one clause** → Expand the IP Transfer clause, show plain English + negotiation tip
6. **Export** → Generate and download the PDF report
7. **Compare** → Upload a second contract, show the diff table
8. **Semantic search** → Type "non-compete" in search, show semantically similar clauses

**Say to judges**: 
> *"Most people sign contracts that could cost them their side projects, their ability to switch jobs, or their right to sue their employer. LexGuard uses Gemini 1.5 Pro's 1 million token context window to read contracts the way a lawyer would — identifying every hidden risk before you sign."*

---

## 14. What Will Impress Judges Most

| Feature | Wow Factor |
|---|---|
| Real-time streaming of clauses as AI finds them | Shows genuine AI pipeline |
| Animated risk gauge | Visual impact on dashboard |
| Plain English + negotiation tip per clause | Practical usefulness |
| Multi-agent pipeline diagram in your deck | Shows architecture depth |
| PDF report download | Polished, production-feel |
| Compare two contracts side by side | Unique, practical feature |
| Industry standard comparison | Nuance beyond simple risk scoring |
| Scenario simulation ("what if enforced") | Impressive reasoning |

---

## 15. Quick Start Checklist

```
□ Create Google Cloud project
□ Enable APIs: Gemini, Document AI, Vertex AI, Cloud Run, Firestore
□ Create Firebase project + link to GCP project
□ Enable Firebase Auth (Google provider)
□ Create Firebase Storage bucket
□ Set up Firestore database
□ Clone this structure, fill in API keys
□ Test backend locally: uvicorn main:app --reload
□ Deploy backend to Cloud Run
□ Build React frontend (npm create vite@latest)
□ Deploy frontend to Firebase Hosting
□ Prepare sample contracts for demo (employment, freelance, SaaS ToS)
□ Record a 2-minute demo video as backup
```

---

*LexGuard — Built for Prompt Wars Hackathon · Powered by Google Cloud + Gemini API*
