<div align="center">

# ✦ &nbsp;MULTI-AGENT OUTFIT STYLIST&nbsp; ✦

### A Neuro-Symbolic Council of Four AI Stylists

**Four autonomous models propose. A symbolic rule engine and live market search verify. An all-to-all peer review decides. One signature look remains.**

<br />

[![Next.js](https://img.shields.io/badge/Next.js-16.4.6-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![React](https://img.shields.io/badge/React-19.3-149ECA?style=for-the-badge&logo=react&logoColor=white)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![Tailwind](https://img.shields.io/badge/Tailwind_CSS-4.3-38BDF8?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev)

[![Live Demo](https://img.shields.io/badge/Live_Demo-Open_App-D4AF37?style=for-the-badge&logo=vercel&logoColor=white)](https://frontend-tau-ten-46.vercel.app)
[![API](https://img.shields.io/badge/API-Live-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://multi-agent-outfit-stylist-simulato.vercel.app/api/health)
[![License](https://img.shields.io/badge/License-MIT-D4AF37?style=for-the-badge)](LICENSE)
[![Repository](https://img.shields.io/badge/Repository-Source-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/MuhammadAsad29/Multi-Agent-Outfit-Stylist-Simulator)

<br />

> *Most "AI stylist" demos are a single prompt wrapped in a chat bubble.*
> *This one is a deliberative system: four rival models, hard cultural constraints, live price evidence, and a full 4×3 cross-examination before anything is recommended.*

</div>

---

## Live Deployment

| Service | URL |
| :-- | :-- |
| **Frontend** · Next.js | <https://frontend-tau-ten-46.vercel.app> |
| **API** · FastAPI | <https://multi-agent-outfit-stylist-simulato.vercel.app> |
| **Health check** | <https://multi-agent-outfit-stylist-simulato.vercel.app/api/health> |
| **Repository** | <https://github.com/MuhammadAsad29/Multi-Agent-Outfit-Stylist-Simulator> |

---

## Table of Contents

| | |
| :-- | :-- |
| [Why This Exists](#why-this-exists) | [The Council](#the-council) |
| [The 5-Step Pipeline](#the-5-step-pipeline) | [Architecture](#architecture) |
| [Feature Highlights](#feature-highlights) | [Tech Stack](#tech-stack) |
| [Quickstart](#quickstart) | [Environment Variables](#environment-variables) |
| [Deploy to Vercel](#deploy-to-vercel) | [API Reference](#api-reference) |
| [Project Structure](#project-structure) | [Engineering Notes](#engineering-notes) |
| [Troubleshooting](#troubleshooting) | [Roadmap](#roadmap) |

---

## Why This Exists

Ask one LLM for an outfit and you get plausible-sounding prose with invented prices and zero cultural grounding.

This project treats styling as a **distributed reasoning problem**:

| The Problem | The Answer |
| :-- | :-- |
| A single model hallucinates local prices | **Live web price evidence** plus deterministic budget clamping |
| Cultural rules are "vibes" in a prompt | **Hard symbolic constraints** in code, per region and event |
| One model's taste is a coin flip | **Four independent proposals**, ranked by peer scores |
| Nobody checks the judge | **Full-mesh all-to-all peer review** (4 × 3 = 12 critiques) |
| Results are a wall of text | **Real-time SSE streaming** into a live editorial interface |

The result is a stylist that can say *"this sherwani is PKR 48,500 at a Karachi atelier, it fits your budget at 71% utilisation, and three of your four peers scored the drape 8.4+."*

---

## The Council

Four models from four different providers — each chosen for a distinct reasoning temperament, not for redundancy.

| # | Agent | Specialisation | Provider | Exact Model ID |
| :-: | :-- | :-- | :-- | :-- |
| **01** | **InclusionAI Stylist** | Cultural Couture & Inclusive Fit | OpenRouter | `inclusionai/ling-3.2-flash` |
| **02** | **DeepSeek Reasoner** | Analytical Proportion & Market Optimisation | TokenHarbor | `deepseek-v4.1-flash:free` |
| **03** | **Gemini Multimodal Stylist** | Colour Theory & Editorial Silhouette | Google GenAI | `gemini-3.8-flash` |
| **04** | **Groq Pragmatist** | Real-World Tailoring & Budget Strategy | Groq | `openai/gpt-oss-120b` |

**Image synthesis:** `gemini-3.1-flash-image` (Google), with a Pollinations fallback.

> **A note on slugs.** Model IDs are copied verbatim from each provider's own `/models` endpoint, because the conventions genuinely differ: **OpenRouter** and **Groq** expect vendor-prefixed slugs (`vendor/model`), while **TokenHarbor** and **Google** expect bare IDs (`model`, `model:free`). Every agent also ships with an ordered fallback chain across providers, so one dead model cannot take down the council.

> **A note on the render.** The generated concept image is deliberately stylised — rough, flat, and obviously synthetic rather than photorealistic. It is a styling reference, not a portrait.

---

## The 5-Step Pipeline

```mermaid
flowchart LR
    A([Client]) -->|"POST /api/simulate/stream"| B[FastAPI]
    B --> C["1 · Intake"]
    C --> C1["Gemini Vision<br/>undertone · silhouette"]
    C --> C2["Text-inferred<br/>profile"]
    C1 --> D["2 · Parallel Generation"]
    C2 --> D
    D --> D1["InclusionAI"]
    D --> D2["DeepSeek"]
    D --> D3["Gemini"]
    D --> D4["Groq"]
    D1 --> E["3 · Symbolic + Live Pricing"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["4 · All-to-All Peer Review"]
    F --> G["5 · Master Consensus"]
    G --> A
```

| Step | What Happens | Why It Matters |
| :-: | :-- | :-- |
| **01** | **Intake.** An optional photo is analysed by Gemini Vision for skin undertone, silhouette build, and aesthetic direction. No photo? A text-inferred profile is used — and labelled honestly as such. | The whole look is conditioned on the *person*, not just the event. |
| **02** | **Parallel Generation.** All four agents independently return a complete look: main garment, bottoms & footwear, jewellery, and a hex/RGB palette. | Four genuinely different starting points, generated concurrently. |
| **03** | **Symbolic Audit + Live Pricing.** Deterministic cultural rulesets, currency validation, and budget ceilings run in code. In parallel, DuckDuckGo search grounds each item in local prices and stores. Each agent then self-audits against that evidence. | Prices are clamped to the evidence range — models cannot simply invent numbers. |
| **04** | **All-to-All Peer Review.** Every agent reviews every other agent's audited proposal — 12 cross-examinations scoring cultural authenticity, silhouette/undertone flattery, and local price feasibility. | The winner is chosen by its peers, not by itself. |
| **05** | **Master Consensus.** Peer scores are aggregated, the top look wins, the runner-up contributes a cross-pollinated accent, and a concept render is generated. | One coherent, itemised, budget-checked signature look. |

---

## Architecture

```mermaid
flowchart TB
    subgraph FE["Frontend · Next.js 16 + Tailwind 4"]
        UI["Studio Input Panel"]
        ARENA["Live Arena · status cards + peer matrix"]
        LOOK["Editorial Lookbook"]
    end

    subgraph BE["Backend · FastAPI (async)"]
        API["/api/simulate/stream · SSE"]
        ORCH["Orchestrator"]
        SYM["symbolic.py<br/>hard constraints"]
        PRICE["pricing_tool.py<br/>live search"]
        LLM["llm_clients.py<br/>retries · fallbacks"]
        POOL["blocking.py<br/>bounded thread pool"]
    end

    subgraph PROV["Model Providers"]
        P1["OpenRouter"]
        P2["TokenHarbor"]
        P3["Google Gemini"]
        P4["Groq"]
    end

    UI --> API
    API --> ORCH
    ORCH --> SYM
    ORCH --> PRICE
    ORCH --> LLM
    LLM --> POOL
    LLM --> P1
    LLM --> P2
    LLM --> P3
    LLM --> P4
    ORCH --> ARENA
    ORCH --> LOOK
```

---

## Feature Highlights

| Capability | What It Does |
| :-- | :-- |
| **Four-Model Council** | Independent proposals from four providers, each with a distinct styling temperament and an ordered fallback chain. |
| **Deterministic Symbolic Layer** | Region- and event-aware garment, footwear, and currency rules enforced in code — not in a prompt. |
| **Live Market Grounding** | Real-time price and store evidence per item, with prices clamped into the observed range. |
| **Honest Labelling** | Vision failures surface as `vision_fallback`; price baselines surface as `market_baseline`. No silent pretending. |
| **Full-Mesh Peer Review** | 12 critiques across 4 agents, streamed cell-by-cell into a clickable 4×4 matrix. |
| **Real-Time SSE Streaming** | Every stage appears as it happens — intake, generation, audit, review, consensus. |
| **Graceful Degradation** | A dead agent, a rate limit, or a failed search degrades the run instead of killing it. |
| **Editorial Interface** | Gold-on-obsidian typography, motion choreography, hex swatches, and a budget utilisation bar. |

---

## Tech Stack

| Layer | Technologies |
| :-- | :-- |
| **Frontend** | Next.js 16 (App Router) · React 19 · TypeScript · Tailwind CSS 4 · Framer Motion · Lucide |
| **Backend** | FastAPI · Pydantic v2 · Uvicorn · httpx · python-dotenv |
| **Models** | OpenRouter · TokenHarbor · Google GenAI SDK · Groq (OpenAI-compatible) |
| **Tools** | DuckDuckGo search (`ddgs`) · Pillow (image optimisation) |
| **Infra** | Vercel (frontend + serverless API) · Docker (optional long-running backend) |

---

## Quickstart

### Prerequisites

- **Python 3.11+** (3.12 recommended)
- **Node.js 20+**
- API keys for **OpenRouter**, **TokenHarbor**, **Google Gemini**, and **Groq**

### 1 · Clone

```bash
git clone https://github.com/MuhammadAsad29/Multi-Agent-Outfit-Stylist-Simulator.git
cd "Multi-agent Outfit Stylist Simulator"
```

### 2 · Configure secrets

```bash
cp .env.example .env
```

Then fill in `.env` at the repository root:

```dotenv
OpenRouter_API_Key=...
TokenHabor_API_Key=...
Gemini_API_Key=...
Groq_API_key=...
```

> `python-dotenv` tolerates spaces and quotes around values, so `Key = "value"` works fine.

### 3 · Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

```bash
# macOS / Linux
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Health check → <http://127.0.0.1:8000/api/health>

### 4 · Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **<http://localhost:3000>**.

---

## Environment Variables

### Backend (root `.env`)

| Variable | Required | Default | Purpose |
| :-- | :-: | :-- | :-- |
| `OpenRouter_API_Key` | Yes | — | Agent 01 (InclusionAI) |
| `TokenHabor_API_Key` | Yes | — | Agent 02 (DeepSeek) |
| `Gemini_API_Key` | Yes | — | Agent 03, vision intake, image synthesis |
| `Groq_API_key` | Yes | — | Agent 04 |
| `OpenAI_API_key` | No | — | Only if you route an agent through `openai` |
| `OPENROUTER_AGENT_1_MODEL` | No | `inclusionai/ling-3.2-flash` | Override agent 01 |
| `TOKENHARBOR_AGENT_2_MODEL` | No | `deepseek-v4.1-flash:free` | Override agent 02 |
| `GEMINI_AGENT_3_MODEL` | No | `gemini-3.8-flash` | Override agent 03 / vision |
| `GROQ_MODEL` | No | `openai/gpt-oss-120b` | Override agent 04 |
| `GEMINI_IMAGE_MODEL` | No | `gemini-3.1-flash-image` | Image synthesis model |
| `CORS_ORIGINS` | No | localhost:3000/3001 | Comma-separated allowed origins |
| `CORS_ORIGIN_REGEX` | No | `https://*.vercel.app` | Preview-deployment origins |
| `LLM_TIMEOUT_SECONDS` | No | `18` | Per-call timeout |
| `SEARCH_TIMEOUT_SECONDS` | No | `8` | Price-search timeout |
| `IMAGE_TIMEOUT_SECONDS` | No | `30` | Image generation timeout |
| `PEER_REVIEW_CONCURRENCY` | No | `4` | Parallel peer-review calls |
| `MAX_IMAGE_BASE64_CHARS` | No | `4000000` | Upload guardrail (Vercel body limit) |

### Frontend

| Variable | Required | Default | Purpose |
| :-- | :-: | :-- | :-- |
| `NEXT_PUBLIC_API_BASE_URL` | Yes (prod) | `http://127.0.0.1:8000` | Backend base URL — **inlined at build time** |
| `NEXT_PUBLIC_SITE_URL` | No | `http://localhost:3000` | Canonical URL for Open Graph metadata |

---

## Deploy to Vercel

The project ships as **two Vercel projects from one repository** — a Python serverless API and a Next.js frontend. Both are already configured; you only add environment variables.

> **Already deployed:** frontend → <https://frontend-tau-ten-46.vercel.app> · API → <https://multi-agent-outfit-stylist-simulato.vercel.app>. The steps below reproduce this setup from scratch.

> **Why two projects?** Vercel deploys one *root directory* per project. Keeping the API and the UI as separate projects gives each one the correct runtime, its own domain, and independent rollbacks.

### Step 0 · Push to GitHub

```bash
git init
git add .
git commit -m "feat: multi-agent outfit stylist simulator"
git branch -M main
git remote add origin https://github.com/MuhammadAsad29/Multi-Agent-Outfit-Stylist-Simulator.git
git push -u origin main
```

### Step 1 · Deploy the backend (FastAPI)

1. **Vercel Dashboard → Add New → Project → Import** your repository.
2. Set **Root Directory** to `backend`.
3. **Framework Preset:** `Other` — leave Build & Output settings empty.
4. **Environment Variables** (Production + Preview):

   ```text
   OpenRouter_API_Key   = <your key>
   TokenHabor_API_Key   = <your key>
   Gemini_API_Key       = <your key>
   Groq_API_key         = <your key>
   ```

5. Click **Deploy**, then note the URL — this project's API is live at `https://multi-agent-outfit-stylist-simulato.vercel.app`.

**What happens automatically**

| Detail | Value |
| :-- | :-- |
| Entrypoint | `backend/main.py` is auto-detected by the Python runtime (it re-exports `app`) |
| Python version | Pinned to **3.12** via `backend/.python-version` |
| Max duration | **300 s** (Vercel default) — enough for the full pipeline |
| Request body | **4.5 MB** — the UI downscales photos to roughly 200 KB |
| Bundle | `backend/.vercelignore` excludes `.venv/` and caches |

**Verify:**

```bash
curl https://multi-agent-outfit-stylist-simulato.vercel.app/api/health
```

You should see `"status": "ok"` with all four providers configured.

### Step 2 · Deploy the frontend (Next.js)

1. **Add New → Project → Import** the *same* repository.
2. Set **Root Directory** to `frontend`.
3. **Framework Preset:** `Next.js` (auto-detected).
4. **Environment Variables:**

   ```text
   NEXT_PUBLIC_API_BASE_URL = https://multi-agent-outfit-stylist-simulato.vercel.app
   NEXT_PUBLIC_SITE_URL     = https://frontend-tau-ten-46.vercel.app
   ```

5. **Deploy.**

> `NEXT_PUBLIC_*` values are baked into the bundle at build time. Changing one requires a **new deployment** — a restart is not enough.

### Step 3 · Close the CORS loop

Back in the **backend** project → **Settings → Environment Variables**, add:

```text
CORS_ORIGINS = https://frontend-tau-ten-46.vercel.app
```

Then **Redeploy** the backend. Preview URLs (`*.vercel.app`) are already covered by `CORS_ORIGIN_REGEX`, so you only list your custom domains.

### CLI alternative

```bash
npm i -g vercel

# Backend
cd backend
vercel --prod

# Frontend
cd ../frontend
vercel --prod
```

Set the environment variables once in the dashboard (or with `vercel env add`), then redeploy.

### Deployment checklist

- [ ] Backend project root = `backend`
- [ ] Frontend project root = `frontend`
- [ ] All four API keys set on the **backend** project
- [ ] `NEXT_PUBLIC_API_BASE_URL` points at the backend
- [ ] `CORS_ORIGINS` on the backend includes the frontend domain
- [ ] `/api/health` returns `"status": "ok"`
- [ ] One full simulation completes end-to-end

### Need longer-running sessions?

Vercel Functions cap at **300 s** (Hobby) and reject request bodies over **4.5 MB**. That comfortably fits this pipeline, but if you run heavier workloads, the included `backend/Dockerfile` deploys unchanged to any container host:

```bash
docker build -t outfit-council-api ./backend
docker run -p 8000:8000 --env-file .env outfit-council-api
```

Works on Render, Railway, Fly.io, Cloud Run, or a plain VPS. Point `NEXT_PUBLIC_API_BASE_URL` at that URL instead.

---

## API Reference

Base URL: `http://127.0.0.1:8000` (local) or your Vercel backend URL.

| Method | Endpoint | Description |
| :-: | :-- | :-- |
| `GET` | `/api/health` | Status plus which providers are configured |
| `GET` | `/api/presets` | Locations, events, and currencies for the UI |
| `POST` | `/api/simulate/stream` | **Server-Sent Events** — the full pipeline, live |
| `POST` | `/api/simulate` | Same pipeline, single JSON response |

### Request body

```json
{
  "prompt": "South Asian Mehndi guest, modern jewel-toned formal",
  "event_type": "Mehndi (Festive Pre-Wedding)",
  "location": "Karachi, Pakistan",
  "currency": "PKR",
  "budget": 85000,
  "image_base64": null,
  "image_mime_type": "image/jpeg"
}
```

`prompt` may be empty **only** if `image_base64` is supplied.

### SSE events

| Event | Payload |
| :-- | :-- |
| `intake_started` | `run_id`, resolved cultural region |
| `intake_completed` | Vision profile (`gemini_vision` / `text_inferred` / `vision_fallback`) |
| `generation_started` | Agent IDs entering generation |
| `agent_generated` | One complete outfit proposal |
| `agent_failed` | `agent_id`, `stage`, error message |
| `symbolic_reasoning_started` | Number of proposals being audited |
| `agent_reasoned` | Symbolic checks, price evidence, self-audit log |
| `peer_review_started` | `total_reviews` (drives the matrix denominator) |
| `peer_review_entry` | One scored critique |
| `consensus_started` | — |
| `consensus_completed` | Master lookbook **including the concept render** |
| `simulation_done` | Full response (image omitted — already delivered) |
| `error` | Truncated error message |

---

## Project Structure

```text
Multi-agent Outfit Stylist Simulator/
├── .env                        # Secrets (git-ignored)
├── .env.example                # Template
├── .gitignore
├── README.md
├── LICENSE
├── backend/
│   ├── main.py                 # Vercel entrypoint shim → app.main:app
│   ├── .python-version         # Pins Python 3.12 on Vercel
│   ├── .vercelignore           # Keeps .venv out of the bundle
│   ├── Dockerfile              # Optional long-running deployment
│   ├── requirements.txt
│   └── app/
│       ├── config.py           # Keys, models, CORS, tuning
│       ├── schemas.py          # Pydantic v2 models + limits
│       ├── symbolic.py         # Cultural & currency hard constraints
│       ├── pricing_tool.py     # Live search → price evidence
│       ├── llm_clients.py      # Async callers, retries, fallbacks, image
│       ├── blocking.py         # Bounded thread pool for sync SDKs
│       ├── orchestrator.py     # 5-step SSE pipeline
│       └── main.py             # FastAPI routes
└── frontend/
    ├── vercel.json             # Next.js preset + security headers
    ├── .env.example
    └── src/
        ├── app/                # Layout, page, global styles
        ├── components/         # StudioInputPanel · SimulatorArena · EditorialLookbook
        └── types/              # Shared TypeScript contracts
```

---

## Engineering Notes

These are the decisions that keep a four-provider, twelve-review pipeline from falling over.

| Concern | Approach |
| :-- | :-- |
| **A model dies mid-run** | Every agent call has retries, backoff, and a cross-provider fallback chain. |
| **An agent fails entirely** | The orchestrator emits `agent_failed` and continues with the survivors; the UI marks the row and column. |
| **All agents fail** | A single, explicit error — never a half-rendered UI pretending success. |
| **Malformed model JSON** | Lenient parsing: fenced blocks, `thinking` stripping, and per-field coercion with sane defaults. |
| **Invented prices** | Self-audited prices are clamped into the evidence range, then hard-capped to the budget. |
| **Duplicate timeouts** | Fallback candidates are de-duplicated before dispatch. |
| **Blocking SDKs** | `google-genai` and `ddgs` run in a bounded thread pool so a hung socket cannot starve the event loop. |
| **Heavy image payloads** | Client downscale, then server Pillow re-encode, then a roughly 3 KB SSE frame sent exactly once. |
| **Partial streams** | The client verifies `consensus_completed` arrived, and cancels the reader otherwise. |

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
| :-- | :-- | :-- |
| `404` from a model | Wrong slug convention | OpenRouter/Groq need `vendor/model`; TokenHarbor/Google need bare IDs |
| CORS error in browser | Frontend origin not allowed | Add it to `CORS_ORIGINS` on the backend, then redeploy |
| `413 Payload Too Large` | Upload over 4.5 MB | The UI downscales automatically; check `MAX_IMAGE_BASE64_CHARS` |
| `504` or stream cuts off | Serverless duration limit | Keep Fluid Compute on (300 s) or use `backend/Dockerfile` |
| Prices look like round baselines | Search was blocked or rate-limited | Expected fallback — evidence is labelled `market_baseline` |
| Blank page after deploy | `NEXT_PUBLIC_API_BASE_URL` missing | Set it and **redeploy** (values are baked at build) |
| Vision fields look generic | Gemini Vision call failed | Profile is labelled `vision_fallback` by design |

---

## Roadmap

- [ ] Persist runs to a database for shareable lookbooks
- [ ] Add per-item price history and volatility signals
- [ ] Expand symbolic rulesets beyond South Asia, the Gulf, and the West
- [ ] Multi-turn refinement — "make it less formal, keep the palette"
- [ ] Exportable PDF lookbook

---

## Author

<div align="center">

**Muhammad Asad**

[![GitHub](https://img.shields.io/badge/GitHub-MuhammadAsad29-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/MuhammadAsad29)
[![Repository](https://img.shields.io/badge/Repository-Multi--Agent--Outfit--Stylist--Simulator-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/MuhammadAsad29/Multi-Agent-Outfit-Stylist-Simulator)

*Built as an exploration of neuro-symbolic multi-agent systems applied to something people actually care about: what to wear.*

</div>

---

## License

Released under the **MIT License**. See [`LICENSE`](LICENSE) for details.

<div align="center">
<br />
<sub>If this project helped you think differently about multi-agent design, consider leaving a star.</sub>
</div>
