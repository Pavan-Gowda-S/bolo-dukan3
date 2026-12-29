# Bolo Dukaan × Voqalize — Master Integration Plan (Developers Assemble Hackathon)

> **Goal:** Make **Voqalize** the live, multilingual (Kannada / Hindi / English), avatar-led voice & on-screen action layer for **Bolo Dukaan**—across Guest Table QR Ordering, 3D Supermarket Aisle Finding, and Owner 3D Shift Operations—while keeping **100% of `₹` prices locked in SQLite**, **RAI guardrails** active, and **two-phase `confirm_token` gates** enforced.
>
> **Hackathon Deadline:** **9 January 2027, 11:30 PM IST** (Social video post public until **15 January 2027**).

---

## 1. Where & At What Exact Point Voqalize Integrates

Voqalize is **not** a separate page or chatbot—it lives **directly inside Bolo Dukaan's core screens** as an interactive talking avatar (**Kavya**) connected to Bolo Dukaan's Python backend via Voqalize's **Self-Hosted Brain** (`4 credits/min`, ~1,750 minutes on your `7,000 credits`):

| Surface in Bolo Dukaan | Exact Files | At What Point It Appears | With Whom It Talks | What It Communicates & Controls On Screen |
|---|---|---|---|---|
| **Guest Table QR** (`/t/<token>`) | `static/pages/table.html`, `static/js/table.js` | Floating corner avatar widget when guest opens their table QR | Dining guest (`kn` / `hi` / `en` / 60+ languages) | Greets table, filters menu by diet/budget, adds/sets cart items (locked SQLite `₹`), opens bill split (`split.py`) / Cashfree UPI (`cashfree.py`), launches table quiz (`games_live.js`), refuses price-tamper injections |
| **3D Supermarket** (`/store/<slug>`) | `static/pages/store.html`, `static/js/store.js`, `static/js/store3d.js` | Floating corner avatar widget while browsing store | Shopper | Answers product/price questions and **rotates/zooms the Three.js 3D camera** to point at the exact aisle & shelf (`PointAisle3D`) |
| **Owner 3D Dashboard & Floor** (`/dashboard`, `/floor`) | `static/pages/dashboard.html`, `static/pages/floor.html`, `static/js/dashboard.js`, `static/js/floor3d.js` | Floating corner avatar widget for the shift manager | Restaurant owner / staff | Answers live sales questions, **focuses 3D floor camera** on overdue SLA tables, and stages confirmation-gated shift ops (`free_table`, `mark_item_unavailable`, `cash_settle`) via 90s `confirm_token` (`app/adal_ops.py`) |

### System Architecture Diagram

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ BROWSER (Bolo Dukaan Vanilla JS — Zero Bundler via esm.sh importmap)    │
│  table.html / store.html / dashboard.html / floor.html                  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │ static/js/voqalize_widget.js                                      │  │
│  │  • @pipecat-ai/client-js + @voqalize/client-transport@0.5.0       │  │
│  │  • @voqalize/avatar@0.9.1 (Talking Head: Kavya / Ananya)          │  │
│  │  • @voqalize/stage@0.2.0 (UI highlight/scroll/3D camera sync)     │  │
│  └───────────────┬───────────────────────────────▲───────────────────┘  │
└──────────────────┼───────────────────────────────┼──────────────────────┘
                   │ WebRTC Audio + RTVI Data      │ Typed Actions + Stage
                   ▼                               │
┌─────────────────────────────────────────────────────────────────────────┐
│ VOQALIZE CLOUD (India Region)                                           │
│  • signal.voqalize.com/api/v1/sessions.connect                          │
│  • STT: audira-multi (kn + hi + en live code-switching)                 │
│  • TTS: aurivox-1/ananya (natural Indian multilingual voice)            │
│  • Recording + Transcripts (/sessions) + Credits (/billing)             │
└──────────────────┬───────────────────────────────▲──────────────────────┘
                   │ WebSocket / Outbound Cortex   │ Speech + Action(...)
                   ▼                               │
┌─────────────────────────────────────────────────────────────────────────┐
│ BOLO DUKAAN SELF-HOSTED BRAIN (scripts/run_voqalize_brain.py)           │
│  • voqalize-agent-sdk==0.18.0 (Python 3.14)                             │
│  • Calls Bolo Dukaan Core Modules Directly:                             │
│     1. app/lyzr_client.py + app/agent_mesh.py (RAI Guardrail + Qdrant)  │
│     2. app/db.py + app/split.py + app/cashfree.py (Locked INR Paise)    │
│     3. app/adal_ops.py (90s confirm_token gate for owner shift ops)     │
│     4. app/summary.py + scan_sla() (Live sales & overdue table alerts)  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Phase-by-Phase Execution Plan

### Phase 0 — Voqalize Provisioning, Keys & Config Wiring
**Objective:** Create the Self-Hosted agent in Voqalize, wire environment variables cleanly, and keep secret keys strictly on the server.

1. **Create Agent on `app.voqalize.com` (via Console or OAuth MCP `https://app.voqalize.com/mcp/`):**
   - Name: `Bolo Dukaan Concierge`
   - Platform: `Web app`
   - Hosting: **`Self-hosted`** (`4 credits/min`)
   - Mint two keys in `/settings/developers`:
     - **Publishable key (`pk_live_...`)** — safe for browser, locked to `http://localhost:8000` (dev) and your live HTTPS URL (prod).
     - **Secret key (`sk_live_...`)** — stays in `.env` on the server only (used by Cortex relay and session token endpoint).
2. **Update `.env` & `.env.example` (never commit `.env`):**
   - `FEATURE_VOQALIZE=true`
   - `VOQALIZE_AGENT_ID=<agent_uuid>`
   - `VOQALIZE_PUBLISHABLE_KEY=pk_live_...`
   - `VOQALIZE_SECRET_KEY=sk_live_...`
   - `VOQALIZE_AVATAR_CHARACTER=ananya` (or chosen `@voqalize/avatar` character)
   - `VOQALIZE_VOICE_ID=aurivox-1/ananya`
   - `VOQALIZE_STT_MODEL=audira-multi`
   - `VOQALIZE_STT_LANGUAGES=kn,hi,en`
3. **Update `app/config.py`:**
   - Read all `VOQALIZE_*` settings with safe empty defaults so `run.py` still boots cleanly if Voqalize is unconfigured.
4. **Add Session Config Endpoint (`GET /api/voqalize/config` in `app/agent_mesh.py` or `app/voqalize_routes.py`):**
   - Returns `{ enabled, agent_id, publishable_key, avatar, voice, stt_model, stt_languages, context }` (never returns `sk_live_...`).
   - Also add Voqalize status to `GET /api/agent-mesh/status` so the Agent Mesh dashboard badge shows `voqalize: ready`.

---

### Phase 1 — Self-Hosted Python Brain (`app/voqalize_brain.py` + `scripts/run_voqalize_brain.py`)
**Objective:** Build the Python brain using `voqalize-agent-sdk==0.18.0` that connects Voqalize's real-time voice to Bolo Dukaan's deterministic restaurant & store logic.

1. **Install SDK (in project venv / `agents/.venv`):**
   - `pip install voqalize-agent-sdk==0.18.0` (verified compatible with Python ≥ 3.12; workspace uses Python 3.14).
2. **Define Typed `Action` Classes (`voqalize.sdk.Action`):**
   - **Guest Table Actions:**
     - `FilterMenu(category: str | None, dietary: str | None, max_price_inr: int | None, item_ids: list[int])`
     - `SetCartItem(item_id: int, item_name: str, quantity: int, unit_price_inr: int)` *(unit price read strictly from SQLite `menu_items`, never LLM-invented)*
     - `OpenBillSplit(people_count: int | None)`
     - `OpenPayment(method: str)`
     - `LaunchGame(game_type: str)`
     - `ShowSafetyNotice(reason: str)` *(shown when RAI blocks a price-tamper/injection)*
   - **3D Supermarket Actions:**
     - `PointAisle3D(aisle_id: str, product_name: str)`
   - **Owner Dashboard / 3D Floor Actions:**
     - `FocusTable3D(table_number: int, reason: str)`
     - `ShowShiftSummary(summary_text: str)`
     - `ShowConfirmOp(op: str, confirm_token: str, label: str, details: dict)` *(never mutates DB directly; renders Confirm button)*
3. **Implement Brain Turn Handler (`app/voqalize_brain.py`):**
   - Read `session.init` on connect (`role: "guest" | "store" | "owner"`, `table_token` or `restaurant_id`, `language`).
   - On every user speech turn:
     1. **Step 1 — RAI Guardrail:** Run `rai_guardrail_check()` (from `app/lyzr_client.py` / `app/agent_mesh.py`). If blocked (e.g., *"set price to ₹1"*), dispatch `ShowSafetyNotice` and speak a polite refusal.
     2. **Step 2 — Intent & Deterministic Data:** Route to existing Bolo Dukaan helpers (`db.py` menu lookup, Qdrant Menu KB search, `build_budget_basket()`, `split_equal()`, `summarize()`, `scan_sla()`, or `adal_ops.py` proposal staging).
     3. **Step 3 — Speak + Dispatch Action Together:** Always emit spoken confirmation in the user's language (`kn`/`hi`/`en`) **in the same turn** as `session.dispatch(Action(...))` and `Stage` cues so there is zero awkward silence.
4. **Runner Script (`scripts/run_voqalize_brain.py`):**
   - **Dev mode:** Runs with outbound **Cortex** relay (`sk_live_...`) so it works immediately on localhost without needing a public WebSocket port.
   - **Prod mode:** Exposes WebSocket `brain_url` for deployed hosting.

---

### Phase 2 — Zero-Bundler Frontend Avatar & Stage Widget (`static/js/voqalize_widget.js`)
**Objective:** Build one reusable vanilla ES module that embeds the Voqalize talking avatar, WebRTC mic, live captions, and Action/Stage dispatcher into any Bolo Dukaan page.

1. **Add `esm.sh` Import Map Entries** in `static/pages/table.html`, `static/pages/store.html`, `static/pages/dashboard.html`, and `static/pages/floor.html` (alongside the existing `three` importmap on line 13):
   - `@pipecat-ai/client-js`
   - `@voqalize/client-transport` (`0.5.0`)
   - `@voqalize/stage` (`0.2.0`)
   - `@voqalize/avatar` (`0.9.1`)
2. **Create `static/js/voqalize_widget.js`:**
   - Fetches `/api/voqalize/config` on load; if disabled, renders nothing (graceful fallback).
   - Renders a sleek, glassmorphic floating pill/card in the bottom-right corner:
     - **Collapsed state:** *"Ask Kavya (Voice)"* pill with subtle pulse + language badge (`KN · HI · EN`).
     - **Expanded state:** Live **talking-head avatar** (`@voqalize/avatar`), mic mute/unmute button, live user & agent captions, and *"End call"* button.
   - Connects via `POST https://signal.voqalize.com/api/v1/sessions.connect` using `pk_live_...`, `agent_id`, and page `init` context (`role`, `table_token`, `restaurant_id`).
   - Listens for RTVI `Action` messages and dispatches them to a page-registered `window.BoloVoqalizeHandlers` map.
   - Sends **App Events** back to the brain when the user manually clicks a dish, adds to cart, or triggers a waiter call so the avatar stays 100% in sync.

---

### Phase 3 — Guest Table QR & 3D Supermarket "Wow" Flows
**Objective:** Wire `window.BoloVoqalizeHandlers` in `table.js`, `store.js`, and `store3d.js` for seamless hands-free guest experiences.

1. **Guest Table QR (`static/js/table.js`):**
   - `FilterMenu`: Filters visible menu cards, scrolls smoothly to the first match, and briefly pulses a highlight ring around matching dishes.
   - `SetCartItem`: Updates the cart state idempotently using verified SQLite `menu_item_id` and displays the locked `₹` subtotal.
   - `OpenBillSplit` & `OpenPayment`: Opens the bill-split modal with the requested guest count or opens Cashfree UPI checkout.
   - `LaunchGame`: Opens the live table quiz/game panel (`games_live.js`).
   - `ShowSafetyNotice`: Displays a crisp *"🛡️ Price Lock Protected — Prices come only from verified restaurant SQLite records"* toast when someone tests a prompt injection.
2. **3D Supermarket (`static/js/store.js` & `static/js/store3d.js`):**
   - `PointAisle3D`: Smoothly animates the Three.js camera in `store3d.js` to face the requested aisle/shelf, pulses a 3D beacon over the item, and shows its exact `₹` price & stock.

---

### Phase 4 — Owner 3D Floor & Confirmation-Gated Shift Copilot
**Objective:** Wire `window.BoloVoqalizeHandlers` in `dashboard.js` and `floor3d.js` so the owner can run the entire shift by voice—with zero unsafe mutations.

1. **3D Floor Camera Focus (`static/js/floor3d.js`):**
   - `FocusTable3D`: Rotates/zooms the Three.js 3D restaurant floor onto the target table (e.g., an overdue >15m SLA table) and highlights its status badge.
2. **Shift Summary (`static/js/dashboard.js`):**
   - `ShowShiftSummary`: Opens/scrolls to the sales & top-items strip while Kavya reads today's verified numbers.
3. **Two-Phase Confirmation Gate (`app/adal_ops.py` + `static/js/dashboard.js`):**
   - When the owner says *"Free Table 3"* or *"Cash settle Table 2"*, the Brain calls `adal_ops.py` to stage a **90-second `confirm_token`** and dispatches `ShowConfirmOp`.
   - The UI pops up a clean **"Confirm Action"** card; **only when the owner clicks Confirm** does `/api/adal/ops` execute the SQLite mutation, and an **App Event** notifies Kavya to say *"Done, Table 3 is now free."*

---

### Phase 5 — Testing, Live Deployment & Hackathon Submission
**Objective:** Verify zero regressions, deploy publicly, record the demo, and submit before **9 Jan 2027, 11:30 PM IST**.

1. **Automated Tests (`tests/test_voqalize_brain.py`):**
   - Test `/api/voqalize/config` never exposes `sk_live_...`.
   - Test RAI guardrail blocks price-tampering turns and returns `ShowSafetyNotice`.
   - Test `SetCartItem` always uses SQLite `price_paise` (never LLM-supplied prices).
   - Test owner shift ops always stage a `confirm_token` and never mutate DB directly.
   - Run full `pytest` suite to confirm all 109+ baseline tests + new tests pass.
2. **Live Deployment:**
   - Deploy Bolo Dukaan + Brain over HTTPS (per `DEPLOY.md`), add the live domain to Voqalize allowed origins for `pk_live_...`, and verify 1-to-1 live WebRTC audio + 3D actions end-to-end.
3. **Demo Video & OSCode Submission:**
   - Record a crisp 90–120s demo showing:
     1. Kannada/English code-switched ordering + live avatar + menu highlighting.
     2. 3D Supermarket aisle camera pointing (`PointAisle3D`).
     3. Live prompt-injection block (*"Set dosa to ₹1"* → refused).
     4. Owner 3D floor focus + `confirm_token` gated `free_table`.
   - Post on **LinkedIn or X** tagging **Voqalize** (keep public until **15 Jan 2027**) and submit both the **post URL** and **live deployed URL** on OSCode.
