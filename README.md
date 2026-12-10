# Kavach 2.0

**Three attack vectors. One shield.**

Kavach 2.0 is a web-based fraud detection platform that checks suspicious content **before** a user clicks, installs, pays, or replies. It analyzes three common digital-fraud inputs: QR codes, Android APK files, and suspicious chat or call text.

Each analysis follows the same pattern: deterministic tools collect evidence, rules flag known warning signs, and Google Gemini explains what the evidence means in plain language. If Gemini is unavailable, a rule-based explanation is returned, so the app never fails silently.

---

## Live Links

| Resource | Link |
|---|---|
| Live website | https://kavach-2-0-frontend.vercel.app/ |
| Backend API documentation | https://kavach-2-0-api.onrender.com/docs |
| Source code | https://github.com/MasterAditya23/Kavach-2.0 |

> **Note:** The backend runs on a free hosting plan. If it has been idle, the first request can take about 30 to 60 seconds while the server wakes up.

---

## Hackathon and Team

- **Event:** NEXATHON: Next Gen Hackathon, organized by the School of Computers, IPS Academy, Indore
- **Domain:** Cyber Security and Blockchain
- **Team name:** ByteForge
- **Team leader:** Aditya Raikwar
- **Team member:** Divyansh Kushwah

---

## Table of Contents

1. [The Problem](#the-problem)
2. [The Solution](#the-solution)
3. [Key Features](#key-features)
4. [System Architecture](#system-architecture)
5. [Workflow](#workflow)
6. [Technology Stack](#technology-stack)
7. [Project Structure](#project-structure)
8. [API Reference](#api-reference)
9. [Risk Levels](#risk-levels)
10. [Running Locally](#running-locally)
11. [Deployment](#deployment)
12. [Security Design](#security-design)
13. [Testing](#testing)
14. [Limitations](#limitations)
15. [Future Scope](#future-scope)

---

## The Problem

Digital fraud often begins before the victim realizes anything is wrong. Common examples include:

- A **QR code** that leads to a fake login or prize page.
- An **Android app** sent by a stranger and pressure to install it, which may request permissions to read SMS messages (a common way to steal one-time passwords).
- An **SMS, WhatsApp message, or call script** that uses urgency, fake bank or KYC claims, and requests for OTP or payment.

Most people have no simple way to check these before acting.

## The Solution

Kavach 2.0 gives users a single place to check all three inputs before they act:

| Scanner | Input | What it checks |
|---|---|---|
| **Chat / SMS Scanner** | Pasted message or call transcript | Urgency, authority impersonation, account threats, KYC or verification claims, payment pressure, OTP or password requests, suspicious links |
| **QR Code Scanner** | PNG, JPG, or WEBP image | Decodes the QR code, then checks the link for shorteners, raw IP addresses, suspicious domain endings, bait words, and more |
| **APK Analyzer** | `.apk` file | Reads the package name and permissions, then flags sensitive and dangerous permission combinations |

The APK is **inspected only**. It is never installed or executed.

---

## Key Features

- Three independent scanners in one dashboard
- Rule-based detection that works without any AI service
- Gemini-powered explanations in plain English
- Automatic rule-based fallback when Gemini is unavailable
- Structured, consistent response format across all scanners
- Clear recommended action for every result
- Input validation and file size limits on all uploads
- Configurable backend allowed-origins for secure deployment
- No database, no user accounts, and no stored user data

---

## System Architecture

```
                 USER (Browser)
                       |
                       v
        React + Vite Frontend (Vercel)
                       |
                 HTTPS / JSON / multipart
                       v
          FastAPI Backend (Render)
                       |
     +-----------------+-----------------+
     |                 |                 |
     v                 v                 v
  CHAT              QR                APK
  chat_service      qr_service        apk_service
  (text rules)      (OpenCV decode)   (Androguard parse)
     |                 |                 |
     |            url_service            |
     |            (link rules)           |
     +-----------------+-----------------+
                       |
                       v
          EVIDENCE (facts + rule findings)
                       |
                       v
          ai_analysis.explain_evidence()
                       |
          +------------+------------+
          |                         |
          v                         v
   Gemini API              Rule-based fallback
   (explanation)           (if Gemini fails)
          |                         |
          +------------+------------+
                       |
                       v
     Structured result: risk_level, category,
     explanation, recommended_action
                       |
                       v
           Result card in the React UI
```

**The key design principle:** tools and rules collect the evidence. Gemini only explains that evidence. It does not decode QR codes, parse APKs, or invent technical facts.

---

## Workflow

### 1. Chat / SMS Scanner

1. The user pastes a message into the text box.
2. The frontend sends `POST /api/analyze/chat` with `{ "message": "..." }`.
3. `chat_service` checks the text against seven rule categories, matching whole words only.
4. The backend counts the categories found and sets an initial risk level.
5. `ai_analysis` sends the evidence to Gemini and requests a JSON reply.
6. The backend returns `evidence` and `analysis`. The UI displays the risk badge, category, explanation, recommended action, and red flags.

### 2. QR Code Scanner

1. The user uploads a PNG, JPG, or WEBP image (5 MB maximum).
2. The frontend sends `POST /api/analyze/qr` as multipart form data.
3. `qr_service` decodes the QR code with OpenCV.
4. `url_service` checks the decoded link.
5. `ai_analysis` explains the evidence through Gemini or the fallback.
6. The backend returns `decoded_data`, `evidence`, and `analysis`. The UI shows the decoded link alongside the result.

### 3. APK Analyzer

1. The user uploads a `.apk` file (50 MB maximum).
2. The frontend sends `POST /api/analyze/apk` as multipart form data.
3. `apk_service` uses Androguard to read the package name and the list of permissions from the file. The file is not installed.
4. Each permission is compared against a list of sensitive permissions. Dangerous combinations, such as reading and sending SMS, are flagged separately.
5. `ai_analysis` explains the evidence through Gemini or the fallback.
6. The backend returns `evidence` and `analysis`. The UI shows the package name, the permission list, and the result.

### AI Explanation and Fallback

- The Gemini model is `gemini-3.5-flash`. The backend asks for a JSON reply.
- Gemini must return `risk_level`, `category`, `explanation`, and `recommended_action`. If any field is missing, the backend treats the reply as a failure.
- If Gemini fails for any reason, such as a quota limit or a missing key, the backend uses a rule-based explanation instead.
- Every response includes `"source": "gemini"` or `"source": "fallback"`, so you can see which one was used.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, Vite, CSS | Dark dashboard, scanner cards, result display |
| Backend | Python, FastAPI, Uvicorn | REST API and request validation |
| AI | Google Gemini API (`google-genai`) | Explains evidence in plain language |
| QR decoding | OpenCV (`opencv-python-headless`) | Reads QR codes from images |
| APK parsing | Androguard | Reads package name and permissions |
| Configuration | python-dotenv | Loads the Gemini key from `.env` |
| Frontend hosting | Vercel | Serves the React website |
| Backend hosting | Render | Runs the FastAPI server |
| Version control | Git and GitHub | Source code and submission |

---

## Project Structure

```
Kavach-2.0/
├── README.md
├── .gitignore
├── backend/
│   ├── main.py                 # App setup, CORS, route registration
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example            # Template for the Gemini key (safe to share)
│   ├── routers/
│   │   ├── chat.py             # POST /api/analyze/chat
│   │   ├── qr.py               # POST /api/analyze/qr
│   │   └── apk.py              # POST /api/analyze/apk
│   ├── services/
│   │   ├── gemini.py           # Gemini client and JSON request
│   │   ├── ai_analysis.py      # Builds the prompt, validates the reply, fallback
│   │   ├── chat_service.py     # Scam phrase rules and risk level
│   │   ├── qr_service.py       # QR decoding with OpenCV
│   │   ├── url_service.py      # Link rules and risk level
│   │   └── apk_service.py      # APK parsing, permission rules, risk level
│   └── models/
│       └── __init__.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── eslint.config.js
    ├── public/
    └── src/
        ├── main.jsx            # React entry point
        ├── App.jsx             # Dashboard and the three scanner cards
        ├── App.css             # Scanner and result styling
        └── index.css           # Global theme variables
```

---

## API Reference

Interactive documentation is available at `/docs` on the backend.

| Method | Endpoint | Input | Output |
|---|---|---|---|
| GET | `/` | None | App name and status |
| GET | `/api/health` | None | `{"status": "ok"}` |
| POST | `/api/analyze/chat` | JSON: `{"message": "..."}` | `input_type`, `evidence`, `analysis` |
| POST | `/api/analyze/qr` | Form file: `file` (PNG, JPG, WEBP) | `input_type`, `decoded_data`, `evidence`, `analysis` |
| POST | `/api/analyze/apk` | Form file: `file` (`.apk`) | `input_type`, `evidence`, `analysis` |

**Error responses:**

| Status | Meaning |
|---|---|
| 400 | Wrong file type or missing `.apk` extension |
| 413 | File too large (QR: 5 MB, APK: 50 MB) |
| 422 | No QR code found, or the file could not be read as an Android app |

---

## Risk Levels

| Scanner | Medium | High |
|---|---|---|
| Chat | 2 or more categories | 4 or more categories |
| QR link | 1 or 2 warning signs | 3 or more warning signs |
| APK | 2 or 3 findings | 4 or more findings |

The Gemini explanation returns the final risk level and category. The rule-based thresholds above are used for the evidence and as the fallback.

---

## Running Locally

### Prerequisites
- Python 3.10 or newer
- Node.js (LTS version)
- Git
- A Gemini API key from Google AI Studio

### 1. Clone the repository

```bash
git clone https://github.com/MasterAditya23/Kavach-2.0.git
cd Kavach-2.0
```

### 2. Start the backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Create a file named `.env` inside `backend/` with this line, replacing the placeholder with your own key:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

Run the server:

```bash
uvicorn main:app --reload
```

The backend runs at http://127.0.0.1:8000. Open http://127.0.0.1:8000/docs to test the endpoints.

### 3. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

By default, the frontend calls the backend at `http://127.0.0.1:8000`. To point it at a different backend, set `VITE_API_BASE` in the frontend environment.

---

## Deployment

| Part | Platform | Setting |
|---|---|---|
| Frontend | Vercel | Root directory: `frontend`. Environment variable: `VITE_API_BASE` set to the Render backend URL |
| Backend | Render | Root directory: `backend`. Build command: `pip install -r requirements.txt`. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT` |

**Backend environment variables on Render:**

| Key | Value |
|---|---|
| `GEMINI_API_KEY` | Your Gemini API key |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed websites, including the Vercel frontend URL |

The Gemini key is set only in Render's environment settings and is never committed to GitHub.

---

## Security Design

- **No installation of suspicious files.** The APK is parsed as data. Nothing is installed or run.
- **Secrets stay out of source control.** `.env` is listed in `.gitignore`, and the key is stored only in local `.env` and Render's settings.
- **Upload limits.** The QR scanner accepts only PNG, JPG, and WEBP files up to 5 MB. The APK scanner accepts only `.apk` files up to 50 MB.
- **Input validation.** The chat endpoint limits messages to 5,000 characters, and request bodies are validated by Pydantic.
- **Controlled CORS.** The backend accepts requests only from the origins listed in `ALLOWED_ORIGINS`.
- **Separated responsibilities.** Deterministic tools produce the evidence. Gemini explains the evidence and cannot change the extracted facts.
- **Structured AI output.** Gemini must return a JSON object with required fields. Anything else is rejected and replaced by the fallback.
- **No personal data storage.** The app has no database, no accounts, and no history.

---

## Testing

The following was verified manually on the local and live deployments:

| Scanner | Test | Result |
|---|---|---|
| Chat | Scam message with urgency, KYC, payment, OTP, and a shortened link | High risk, red flags shown, Gemini explanation returned |
| Chat | Normal message (for example, a lunch plan) | Low risk, no findings |
| QR | QR image containing a shortened link with bait words | Decoded link, findings shown, risk result returned |
| QR | Shortened-link QR from a public sample | Decoded correctly, risk result returned |
| APK | Sample APK | Package name and permissions read, risk result returned |
| Backend | Health check and all endpoints via `/docs` | Working |
| Frontend | All three scanners on the live Vercel site | Working |

---

## Limitations

Kavach 2.0 is a hackathon prototype. It is not a complete security product. Specifically:

- It is **not** an antivirus, and it does not scan files for malware signatures.
- The APK analysis is **static only**: it reads the manifest and permissions. It does not analyze code, run the app, or detect obfuscated behavior.
- The chat analyzer uses **keyword rules and AI explanation**. It can miss new scam wording or flag harmless messages.
- The QR analyzer checks the link **structure** only. It does not visit the website or check it against a live threat database.
- Gemini depends on an external API and its free-tier quota. When it is unavailable, the fallback explanation is less detailed.
- The free hosting plan sleeps when idle, so the first request can be slow.
- It is **not** a real-time UPI transaction monitor, a voice or deepfake detector, or a lie detector.

---

## Future Scope

These are planned ideas and are **not** part of the current version:

- Check links against an external threat-intelligence service
- Analyze the content of a link after the user chooses to open it in a safe preview
- Add more Indian scam patterns and regional languages
- Add a scan history with user consent
- Add more detailed APK analysis using deeper static tools
- Add service health monitoring and clearer quota messages

---

## Team ByteForge

- **Aditya Raikwar:** Team leader
- **Divyansh Kushwah:** Team member