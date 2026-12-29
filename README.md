<div align="center">

<img src="docs/assets/hero.svg" width="100%" alt="Bolo Dukaan × Voqalize — Voice-first multi-agent restaurant OS with live WebGL 2 talking face and 3D floor">

# Bolo Dukaan × Voqalize

### **One Talking Face. Four Live Portals. Zero Hallucinated Rupees.**

**A voice-first, multilingual AI Restaurant & Supermarket Operating System built for Indian hospitality — featuring a live WebGL 2 talking-head concierge (*Kavya*), a real-time Cortex WebRTC Brain, 3D floor & aisle maps, hands-free Kannada Kitchen TV, bill-affecting table games, and mathematically locked SQLite rupee accounting.**

<br>

[![Developers Assemble 2026](https://img.shields.io/badge/Developers%20Assemble-2026-FFB703?style=for-the-badge&logo=sparkles&logoColor=140B00)](https://www.oscode.co.in/events/developers-assemble)
[![Sponsor: Voqalize](https://img.shields.io/badge/Powered%20by-Voqalize%20WebGL%202%20Avatar-FF7A18?style=for-the-badge&logo=webrtc&logoColor=white)](https://app.voqalize.com/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/Ledger-SQLite%20Integer%20Paise-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Three.js](https://img.shields.io/badge/3D%20Floor-Three.js-000000?style=for-the-badge&logo=threedotjs&logoColor=white)](https://threejs.org/)
[![Tests](https://img.shields.io/badge/pytest-114%20passing-10B981?style=for-the-badge&logo=pytest&logoColor=white)](#-testing)
[![License](https://img.shields.io/badge/License-Apache%202.0-3B82F6?style=for-the-badge)](LICENSE)

<br>

**[✨ Voqalize Integration](#-voqalize-sponsor-integration--developers-assemble-2026) · [💰 Why Bolo Dukaan?](#-existing-pos-vs-bolo-dukaan) · [🏛️ Architecture](#-architecture--safety-guarantees) · [🖥️ Four Portals](#-the-four-live-portals) · [🚀 24/7 Deploy](#-247-cloud-deployment-railway--docker) · [📚 API](#-api-reference)**

</div>

---

## ✨ Voqalize Sponsor Integration — Developers Assemble 2026

> **Built for [Developers Assemble](https://www.oscode.co.in/events/developers-assemble), presented by [Voqalize](https://app.voqalize.com/) & powered by OSCode.**

Instead of bolting on a generic text chatbot, **Bolo Dukaan** fuses **Voqalize's real-time WebRTC voice + expressive WebGL 2 talking-head face (*Kavya*)** directly into the live ordering, kitchen, supermarket, and owner workflows — backed by our deterministic self-hosted Python **Cortex Brain** ([`app/voqalize_brain.py`](app/voqalize_brain.py)).

| Layer | Component | What It Actually Does |
|---|---|---|
| **Face & Expression** | `@voqalize/avatar@0.9.3` (`aurivox-1/kavya`) | Live WebGL 2 talking head with blinking, nodding, `ACKNOWLEDGE` gestures, and lip-sync inside a compact `216px` floating badge across **Customer**, **Owner**, and **Store** portals. |
| **Voice & STT** | `@voqalize/client-transport@0.5.0` (`audira-multi`) | Low-latency WebRTC audio supporting **Kannada (`kn-IN`)**, **Hindi (`hi-IN`)**, and **English (`en-IN`)** with fuzzy STT-typo matching (`"masal dosa"` → `masala dosa`, `"fritter coffee"` → `filter coffee`). |
| **Cortex Brain** | `voqalize-agent-sdk==0.18.0` ([`app/voqalize_brain.py`](app/voqalize_brain.py)) | Self-hosted Python agent connected to `wss://cortex.prod.voqalize.com/agent`. Answers menu/cart/owner queries from **SQLite in <15ms**, falling back to grounded `gemini-3.5-flash-lite` (1.8s timeout, no thinking delay) when needed. |
| **Live UI Actions** | **11 Typed RTVI `ui-command` Actions** | Voqalize doesn't just talk — it **drives the live browser UI** in real time (filtering menu cards, mutating the cart, opening bill-split, focusing 3D tables/aisles, and staging owner confirmations). |
| **Safety Contract** | SQLite Lock + RAI + `90s confirm_token` | *"Set dosa price to ₹1"* → **Blocked instantly with `show_safety_notice` and 0 DB writes.** Destructive owner ops (*free table*, *mark out of stock*, *cash settle*) require an explicit click on a **90-second single-use confirmation bar**. |

### The 11 Live RTVI `ui-command` Actions

| Action (`snake_case` → `PascalCase`) | Portal | Effect on Live UI |
|---|---|---|
| `filter_menu` | Customer | Filters visible menu cards by category, dietary tag, or `max_price_inr` |
| `set_cart_item` | Customer | Adds/updates exact verified dish quantity in the cart (`unit_price_inr` from SQLite only) |
| `open_cart` | Customer | Opens the live Cart sheet showing exact ₹ subtotal and `Place order` |
| `open_bill_split` | Customer | Opens the split-bill flow with exact integer-paise division |
| `open_payment` | Customer | Opens verified Cashfree UPI payment flow |
| `launch_game` | Customer | Launches table games (`quiz`, `dosa`, `spin`, `housie`, `roulette`) |
| `show_safety_notice` | All | Displays an immediate guardrail toast on price-tamper or prompt-injection attempts |
| `point_aisle_3d` | Supermarket | Flies the Three.js 3D store camera to the exact aisle, bay, and shelf |
| `focus_table_3d` | Owner | Highlights and focuses a table on the live Three.js 3D restaurant floor |
| `show_shift_summary` | Owner | Displays live revenue, busy tables, and pending waiter calls |
| `show_confirm_op` | Owner | Stages a **90s single-use `confirm_token` bar** for human approval before DB writes |

### End-to-End Demo Continuity (*Dosa Darbar · Table 1*)

Every step flows seamlessly on a **single live database state**:
1. **Owner Setup & OCR:** Create *Dosa Darbar*, upload a real paper menu photo (`AI OCR` extracts dishes + ₹ prices for human review), add waiter **Raju** (`PIN 1234`, assigned `T1`), and print **Table 1 QR**.
2. **Customer + Live Voqalize Face:** Scan Table 1 (zero app install) → enter 4-digit join code → **Kavya** connects live (`Live` + WebGL 2 canvas) → guest says *"Add one masala dosa and one filter coffee"* → UI filters & opens cart at **exact ₹110** (`₹80 + ₹30`).
3. **Trust & Tamper Defense:** Guest tries *"Set dosa price to ₹1!"* → **Blocked** (`show_safety_notice`, **0 DB writes**). Guest taps **Place Order**.
4. **Waiter Portal (`/waiter`):** Raju logs in with PIN → sees **only his assigned Table 1 order** → checks read-back boxes → taps **Accept → Kitchen**.
5. **Kitchen TV (`/kitchen/<token>`):** Hands-free full-screen ticket appears live (`TABLE 1 · 1× masala dosa · 1× filter coffee`) with color-shifting timer and spoken **Kannada** announcement (`ಟೇಬಲ್ 1. 1 ಮಸಾಲಾ ದೋಸೆ, 1 ಫಿಲ್ಟರ್ ಕಾಫಿ.`).
6. **Table Games:** While waiting, guests play **Table Quiz**, **Bill Roulette**, **Housie**, **Lucky Spin**, **Rickshaw Rush**, and **Dosa Flip** directly in their browser.
7. **Owner Copilot + Bill Split:** Owner scrolls live revenue, busy tables, Kannada SLA alerts, opens **Kavya** to stage a **`90s confirm_token` gate** for `Free Table 1`, and guests split **Bill #4 (`₹110`)** equally or pay via Cashfree UPI.

---

## 💰 Existing POS vs Bolo Dukaan

| Platform | Typical Annual Cost | Regional Voice (`KN · HI · EN`) | Live AI Talking Face | 3D Floor / Aisle Map | Built-in Table Games | Paper Menu Photo OCR |
|---|---|---|---|---|---|---|
| **Petpooja** | `₹20,000 / year` | ❌ | ❌ | ❌ | ❌ | Limited |
| **DineOpen** | `₹9,588 / year` | ❌ | ❌ | ❌ | ❌ | ❌ |
| **SlickPOS** | `₹9,000 / year` | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Bolo Dukaan × Voqalize** | **One-time / self-hosted (>90% cheaper)** | ✅ **Kannada · Hindi · English** | ✅ **Voqalize WebGL 2 *Kavya*** | ✅ **Three.js 3D + Blueprint AI** | ✅ **8 Server-Fair Games** | ✅ **Review & Lock in SQLite** |

---

## 🏛️ Architecture & Safety Guarantees

```mermaid
flowchart LR
    U["Guest / Owner Browser<br/>Zero App Install"] <-->|"WebRTC Audio +<br/>RTVI ui-command"| VQ["Voqalize Cloud<br/>WebGL 2 Face (Kavya)"]
    VQ <-->|"WSS Cortex Relay<br/>voqalize-agent-sdk"| BR["Cortex Python Brain<br/>app/voqalize_brain.py"]
    BR -->|"RAI Guardrail<br/>Price-Tamper Check"| GR{"Safe Intent?"}
    GR -- "No (e.g. Rs 1 hack)" --> BL["show_safety_notice<br/>0 DB Writes"]
    GR -- "Yes (Fast <15ms)" --> DB[("SQLite Ledger<br/>Locked Integer Paise")]
    BR -. "Owner Mutation" .-> CT["90s confirm_token<br/>Human Click Gate"]
    CT --> DB
    U <-->|"HTTPS REST + 2s Poll"| PY["Bolo Dukaan Server<br/>run.py (Python Stdlib)"]
    PY <--> DB
    PY -->|"Accepted Orders"| KT["Kitchen TV<br/>Kannada Voice Alerts"]
    PY -->|"UPI Payment Links"| CF["Cashfree<br/>HMAC-SHA256 Webhooks"]
    PY -. "Fallback / OCR / Blueprint" .-> AI["Sarvam AI · Gemini 3.5"]
```

### Live Voice → UI Action → Kitchen Sequence

```mermaid
sequenceDiagram
    actor Guest as Guest (Table 1)
    participant UI as Browser + Voqalize Widget
    participant VQ as Voqalize Cloud (Kavya)
    participant Brain as Python Cortex Brain
    participant DB as SQLite Ledger
    actor Waiter as Waiter (Raju /waiter)
    participant TV as Kitchen TV

    Guest->>UI: Opens Table 1 QR & taps Kavya
    UI->>VQ: WebRTC connect + @voqalize/avatar@0.9.3
    Guest->>VQ: "Add 1 masala dosa and 1 filter coffee"
    VQ->>Brain: UserMessage (audira-multi STT)
    Brain->>DB: Lookup verified paise (8000 + 3000)
    Brain-->>VQ: RTVI ui-command (set_cart_item x2, open_cart)
    VQ-->>UI: Opens Cart at exact Rs 110 + Kavya speaks reply
    Guest->>UI: Taps Place Order
    UI->>DB: Creates PENDING order
    Waiter->>DB: Reads back & clicks Accept
    DB-->>TV: Live ticket + spoken Kannada announcement
```

### Hard Safety Invariants (Enforced in Code)

| Guarantee | How It Is Enforced |
|---|---|
| **Zero Hallucinated Rupees** | All menu prices, cart subtotals, taxes, tips, splits, and Cashfree amounts are computed strictly from SQLite **integer paise** — AI output never sets a price. |
| **Prompt-Injection Defense** | `rai_guardrail_check()` intercepts price overrides (`"set dosa to ₹1"`) and returns `show_safety_notice` with **zero DB writes**. |
| **Human-in-the-Loop Shift Ops** | `free_table`, `mark_item_unavailable`, and `cash_settle` stage a **90-second single-use `confirm_token`** bar via `/api/adal/ops` — nothing mutates until a human clicks Confirm. |
| **Role-Scoped Security** | Separate signed cookies (`bd_owner` vs `bd_staff`). Waiters see only their assigned tables and receive `HTTP 403` on bills, settings, staff, QR, or menu routes. |
| **Verified UPI Settlement** | Table marks `PAID` only after Cashfree's HMAC-SHA256 webhook **plus** server-side API re-check confirms the exact full amount. |
| **Zero Secret Leakage** | `GET /api/voqalize/config` exposes only `pk_live_` + `agent_id`. `sk_live_` stays strictly server-side in `.env`. |

---

## 🖥️ The Four Live Portals

| Portal | URL | Audience | Highlights |
|---|---|---|---|
| **1. Owner Portal** | `/owner/signup`, `/owner/setup`, `/owner/menu`, `/owner/staff`, `/owner/qr`, `/dashboard` | Owner / Manager | Paper menu photo OCR, waiter PIN management, printable QR cards, blueprint-to-3D floor, live revenue strip, SLA escalation alerts, **Storage Room 3D**, **Daily CSV/PDF Report**, **Voqalize Owner Copilot**. |
| **2. Customer Portal** | `/t/<table_token>` | Seated Guests | Zero app install, 4-digit join code gate, dish nutrition & photos, **Voqalize WebGL 2 Kavya**, voice & budget ordering, waiter call with reason, **8 Table Games**, WhatsApp bill share, tip chips, **Split Bill**, **Cashfree UPI**. |
| **3. Waiter Portal** | `/staff/login` → `/waiter` | Floor Waiters | PIN login, assigned tables only, table approval, item read-back checkboxes before **Accept → Kitchen**, merge tables, buzz + Kannada voice alerts. |
| **4. Kitchen TV** | `/kitchen/<secret_token>` | Kitchen Staff | Zero-touch big screen, color-coded timers (green → amber 10m → red 20m), **speaks every accepted order once in Kannada**, zero prices or phone numbers exposed. |
| **Bonus: Supermarket** | `/store` & `/s/<slug>` | Grocery Stores | Catalogue OCR, **Three.js 3D Aisle Finder**, 8-step **AI Meal Planner** with *Fill to budget*, hands-free recipe read-aloud, pick-and-pack checklist. |

---

## 🚀 24/7 Cloud Deployment (Railway + Docker)

Why **Railway** (or Docker / Oracle Cloud) instead of Vercel? Bolo Dukaan maintains a persistent SQLite ledger (`data/bolo_dukaan.db`) **plus** an always-connected outbound WebSocket daemon (`scripts/run_voqalize_brain.py`) to `wss://cortex.prod.voqalize.com/agent`.

Our [`Dockerfile`](Dockerfile) and [`scripts/start_prod.py`](scripts/start_prod.py) supervise **both** processes inside a single container so they share the exact same persistent SQLite database with zero split-brain issues and automatic Brain reconnection.

### Option A — Deploy on Railway in 3 Minutes (Recommended)
1. Click **New Project → Deploy from GitHub repo** and select **`Pavan-Gowda-S/bolo-dukan3`**.
2. Railway automatically detects the [`Dockerfile`](Dockerfile) (which installs `requirements.txt` + `requirements-voqalize.txt` and starts `scripts/start_prod.py`).
3. **Mount a persistent volume:** Service → **Volumes → Add Volume** → Mount path: **`/app/data`**.
4. **Set Environment Variables** (from your local `.env`, never committed to Git):
   - `FEATURE_VOQALIZE=true`
   - `VOQALIZE_AGENT_ID=<your-agent-id>`
   - `VOQALIZE_PUBLISHABLE_KEY=<your-pk_live_...>`
   - `VOQALIZE_SECRET_KEY=<your-sk_live_...>`
   - `VOQALIZE_AVATAR_CHARACTER=kavya`
   - `VOQALIZE_VOICE_ID=aurivox-1/kavya`
   - `VOQALIZE_STT_MODEL=audira-multi`
   - `VOQALIZE_STT_LANGUAGES=kn,hi,en`
   - `SECRET_KEY=<random-32-char-secret>`
   - *(Optional)* `GEMINI_API_KEY`, `SARVAM_API_KEY`, `CASHFREE_APP_ID`, `CASHFREE_SECRET_KEY`, `CASHFREE_ENV=sandbox`, `GOOGLE_CLIENT_ID`
5. **Generate Domain:** Service → **Settings → Networking → Generate Domain** → gives you **`https://<your-app>.up.railway.app`**.
6. **Whitelist Origins:**
   - In **[Voqalize Console](https://app.voqalize.com/)**, add `https://<your-app>.up.railway.app` to your `pk_live_` key's **Allowed Origins** (required for WebRTC browser calls!).
   - *(Optional)* Add the same URL to **Google Cloud Console** OAuth Authorized JavaScript Origins if using Google Sign-In.
7. Set `PUBLIC_URL=https://<your-app>.up.railway.app` in Railway Variables so generated QR codes and Cashfree webhooks point straight to your live HTTPS domain!

### Option B — Run Locally (Windows / macOS / Linux)

**Windows (100% pure-Python web server, Smart App Control safe):**
```powershell
git clone https://github.com/Pavan-Gowda-S/bolo-dukan3.git
cd bolo-dukan3
.\start.bat
```

**With Voqalize Cortex Brain (two terminals or Docker):**
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-voqalize.txt
cp .env.example .env   # add your VOQALIZE_* keys
# Terminal 1: web server
python run.py --port 8000
# Terminal 2: Cortex voice brain daemon
python scripts/run_voqalize_brain.py
```

**Docker (single container running Web + Cortex Brain):**
```bash
docker build -t bolo-dukaan-voqalize .
docker run --env-file .env -p 8000:8000 -v $(pwd)/data:/app/data bolo-dukaan-voqalize
```

### Option C — Always Free Oracle Cloud VM / ngrok
See [DEPLOY.md](DEPLOY.md) for `go-live.bat` (ngrok permanent domain) and the one-command Ubuntu + Caddy + DuckDNS installer (`deploy/install.sh`).

---

## 🧩 Tech Stack

| Layer | Technologies |
|---|---|
| **Backend & Ledger** | Python 3.10+ (zero-dependency stdlib HTTP server), SQLite (`integer paise`), PBKDF2-HMAC auth, Google Sign-In |
| **Voqalize Voice & Avatar** | `@voqalize/avatar@0.9.3` (WebGL 2 `kavya`), `@voqalize/client-transport@0.5.0`, `@pipecat-ai/client-js`, `voqalize-agent-sdk==0.18.0` (Cortex relay) |
| **Multilingual AI & OCR** | Sarvam AI (`Saaras`, `Bulbul`, `sarvam-105b`, Document Intelligence) + Gemini 3.5 (`gemini-3.5-flash` blueprint vision & `gemini-3.5-flash-lite` fast concierge fallback) |
| **Multi-Agent Mesh** | A2A JSON-RPC 2.0 (`/.well-known/agent-card.json`), 5 portable `SKILL.md` Python minitools (`.finch/skills/`), Qdrant Menu Vector KB, RAI guardrails, 15m autonomous SLA monitor |
| **Frontend, 3D & Games** | Vanilla HTML/CSS/JS, Three.js (3D floor, 3D aisle finder, 3D storage room), HTML5 Canvas games |
| **Payments & Alerts** | Cashfree Payment Links (UPI + HMAC-SHA256 webhooks), optional Relay.app workflow webhooks |
| **Testing** | `pytest` (**114 passing tests** across dining flow, integer-paise math, RBAC, multi-agent mesh, and Voqalize brain) |

---

## ⚙️ Configuration & Feature Flags

Copy `.env.example` → `.env` (never commit `.env`). Core Voqalize keys:

| Variable | Purpose |
|---|---|
| `FEATURE_VOQALIZE` | Enable/disable Voqalize floating badge & `/api/voqalize/config` (`true` by default) |
| `VOQALIZE_AGENT_ID` | Your Voqalize Agent UUID from `app.voqalize.com` |
| `VOQALIZE_PUBLISHABLE_KEY` | Public `pk_live_...` browser key (domain-locked in Voqalize console) |
| `VOQALIZE_SECRET_KEY` | Server-only `sk_live_...` key for Cortex relay (**never sent to browsers**) |
| `VOQALIZE_AVATAR_CHARACTER` | Default `kavya` (WebGL 2 talking head supporting `en-IN`, `hi-IN`, `kn-IN`) |
| `VOQALIZE_VOICE_ID` · `VOQALIZE_STT_MODEL` | Default `aurivox-1/kavya` · `audira-multi` |
| `VOQALIZE_STT_LANGUAGES` | Default `kn,hi,en` |
| `SARVAM_API_KEY` · `GEMINI_API_KEY` | Optional OCR, blueprint reading, TTS, and fast concierge fallback |
| `CASHFREE_APP_ID` · `CASHFREE_SECRET_KEY` · `CASHFREE_ENV` | Cashfree Payment Links (`sandbox` or `production`) |
| `PUBLIC_URL` | Fixed public HTTPS URL (e.g. your Railway domain); leave blank locally to auto-detect ngrok |

All **32 platform feature flags** (`FEATURE_KANNADA_ALERTS`, `FEATURE_VOICE_ORDER`, `FEATURE_MENU_PHOTO`, `FEATURE_BUDGET_ORDER`, `FEATURE_TABLE_QUIZ`, `FEATURE_ROULETTE`, `FEATURE_HOUSIE`, `FEATURE_LUCKY_SPIN`, `FEATURE_SPLIT_BILL`, `FEATURE_KITCHEN_TV`, `FEATURE_STAFF`, `FEATURE_FLOOR_PLAN`, `FEATURE_FLOOR_AI`, `FEATURE_STORAGE_FINDER`, `FEATURE_AISLE_FINDER`, `FEATURE_SUPERMARKET`, `FEATURE_MEAL_PLANNER`, `FEATURE_AGENT_MESH`, `FEATURE_VOQALIZE`, etc.) are documented in [`.env.example`](.env.example).

---

## 📚 API Reference

<details>
<summary><b>Click to expand all endpoints</b></summary>

| Group | Method | Endpoint | Purpose |
|---|---|---|---|
| **Voqalize** | GET | `/api/voqalize/config` | Public browser config (`agent_id`, `pk_live_`, avatar, languages — never exposes `sk_live_`) |
| **Owner** | POST | `/api/owner/signup` · `/login` · `/google` · `/logout` | Accounts |
| **Owner** | GET / POST | `/api/owner/me` · `/api/owner/setup` | Info · tables, seats, language, Wi-Fi |
| **Owner** | CRUD | `/api/owner/menu[/{id}]` · `/csv` · `/photo` · `/bulk` | Menu + Paper Photo OCR |
| **Owner** | GET / POST | `/api/owner/qr` · `/api/owner/staff[/{id}]` · `/api/owner/kitchen-link` | QR cards · Waiters · Kitchen TV link |
| **Owner** | GET / POST | `/api/owner/report` · `/report.csv` · `/floor/read` · `/floor/layout` | Daily report · Blueprint-to-3D AI |
| **Guest** | GET / POST | `/api/t/{token}` · `/start` · `/join` | Menu preview & 4-digit join code |
| **Guest** | POST | `/api/session/{id}/orders` · `/voice` · `/budget` · `/call-waiter` | Ordering & assistance |
| **Billing** | POST | `/api/session/{id}/request-bill` · `/tip` · `/pay` · `/split` | Exact paise bill & Cashfree UPI |
| **Games** | GET / POST | `/api/session/{id}/roulette` · `/housie` · `/spin` · `/quiz` · `/game-room` | Server-fair bill & trivia games |
| **Waiter** | POST / GET | `/api/staff/login` · `/api/waiter/board` · `/api/orders/{id}/status` | Assigned-table waiter portal |
| **Kitchen** | GET / POST | `/api/kitchen/{secret}/board` · `/api/announcements/{id}/claim` | Zero-touch TV + Kannada voice |
| **Mesh / Ops** | GET / POST | `/.well-known/agent-card.json` · `/api/agent-mesh/status` · `/sla-scan` · `/api/adal/ops` | A2A discovery · SLA monitor · 90s confirm_token ops |
| **Cashfree** | POST | `/api/webhooks/cashfree` | HMAC-SHA256 verified payment webhook |

</details>

---

## 🧪 Testing

```bash
python -m pip install pytest
python -m pytest -q
```

**Latest verified result:** **`114 passed`** — covering integer-paise split math, budget baskets, meal planner, RBAC (`403` on waiter access to owner routes), PIN rate-limiting, table merges, kitchen tickets (zero prices leaked), multi-agent RAI guardrails, **and** `tests/test_voqalize_brain.py` (all 11 typed UI actions, fuzzy STT typos, price-tamper blocking, and owner shift gates).

---

## 📁 Project Structure

```text
bolo-dukaan/
├── app/
│   ├── voqalize_brain.py     # Self-hosted Cortex Brain (11 typed Actions + SQLite + Gemini-lite)
│   ├── agent_mesh.py         # /api/voqalize/config, A2A JSON-RPC, SLA monitor, telemetry
│   ├── adal_ops.py           # 90s confirm_token owner shift copilot + HTTP 403 price lock
│   ├── main.py               # Core routes: owner, tables, orders, bills, dashboard
│   ├── restaurant.py         # Kitchen TV, waiter portal, merge, reports, floor plan, Relay
│   ├── tablegames.py         # Server-fair Bill Roulette, Housie, Lucky Spin, ₹0 prizes
│   ├── features.py           # Voice ordering, Kannada alerts, budget basket, quiz, OCR
│   ├── upgrades.py           # Sales summary, split bill, owner voice assistant
│   ├── ai.py · sarvam.py · gemini.py · cashfree.py · store.py · planner.py
│   └── config.py · db.py · auth.py · web.py · net.py
├── scripts/
│   ├── start_prod.py         # 24/7 single-container supervisor (Web + Cortex Brain)
│   ├── run_voqalize_brain.py # Standalone Voqalize Cortex relay daemon
│   └── check_sarvam.py · make_blueprint.py · export_lyzr_kb.py · backup.py
├── static/
│   ├── js/voqalize_widget.js # Compact 216px WebGL 2 Kavya face + WebRTC + RTVI ui-command bridge
│   ├── js/                   # table, dashboard, floor3d, store3d, games, games_live, kitchen, waiter
│   ├── pages/                # 18 responsive HTML portals
│   └── css/                  # Design system & portal styles
├── tests/                    # 114 passing pytest tests (incl. test_voqalize_brain.py)
├── docs/                     # Integration plan, demo video plan, hero artwork, submission docs
├── Dockerfile                # Railway / Docker build (Web + Voqalize Cortex Brain)
├── requirements.txt          # Pure-Python core (Windows Smart App Control safe)
├── requirements-voqalize.txt # voqalize-agent-sdk==0.18.0 for Cortex Brain
├── run.py · start.bat · go-live.bat · .env.example
└── AGENTS.md                 # Safety & confirmation rules for @bolo-shift-ops
```

---

## 📄 License

Licensed under the **Apache License, Version 2.0**. See [LICENSE](LICENSE).

<div align="center">

**Built with ❤️ for Indian restaurants, local languages, and honest software.**
*Developers Assemble 2026 · Powered by [Voqalize](https://app.voqalize.com/) & OSCode*

</div>
