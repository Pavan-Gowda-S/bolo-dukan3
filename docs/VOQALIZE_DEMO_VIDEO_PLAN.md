# Bolo Dukaan × Voqalize — Master End-to-End Pitch & Demo Video Plan

> **Event:** *Voqalize Presents Developers Assemble, Powered by OSCode*  
> **Audience:** Anyone — including a judge or viewer who has **never heard of Bolo Dukaan before** — walks away thinking: *"Whoa, I completely understand this startup, every portal, the entire workflow, and why their Voqalize integration is unreal."*  
> **Format:** **1080p (1920×1080), 30fps, ~3:30 (210s)** · crisp startup pitch pacing · burnt-in captions · distinct voices (Narrator `en-IN-NeerjaNeural`, Kannada Kitchen `kn-IN-SapnaNeural`, Guest/Owner clips, Live Kavya Voice) · upbeat ducked music bed.  
> **Output:** `video_demo/BOLO_DUKAAN_VOQALIZE_2026.mp4` + `video_demo/qa_voqalize_sheet.jpg` + LinkedIn/X post draft.

---

## 1. Visual Signature: The "Golden Sponsor Spotlight" + Portal Progress Bar

1. **Top-Right Persistent Portal Tracker (subtle pill):**
   - Smoothly updates across the **4 Portals + Supermarket**:
     `PORTAL 1 · OWNER` → `PORTAL 2 · CUSTOMER` → `PORTAL 3 · WAITER` → `PORTAL 4 · KITCHEN TV` → `BONUS · 3D STORE`
2. **Every Time Voqalize (Kavya) Enters — Automatic Golden Sponsor Spotlight:**
   - **Animated Golden Glow Border + Corner Brackets (`#FFB703` → `#FFD166`)** locked onto `#vqPanel` (Kavya's photorealistic WebGL 2 face) AND onto whatever UI element Voqalize just changed (`filter_menu` cards, `#cartBar`, `#cartSheet`, `show_safety_notice` shield, `floor3d` table, `#vqConfirmBar`, `store3d` aisle).
   - **Golden Badge:** `★ POWERED BY VOQALIZE` + crisp 1-line tech callout (`@voqalize/avatar@0.9.3 · WebGL 2`, `RTVI ui-command → set_cart_item`, `Cortex Self-Hosted Brain · 0.01s`).
   - **Smooth Punch-In Zoom (`1.0× → 1.3×`)** toward the golden-highlighted face/action so viewers on LinkedIn/X mobile immediately see lip-sync expressions and locked `₹` numbers.
3. **Clean Lower-Third Captions & Tech Strip:**
   - Color-coded speaker pills: `NARRATOR` (white) · `GUEST` (sky) · `OWNER` (amber) · `★ KAVYA / VOQALIZE` (gold).

---

## 2. Complete End-to-End Storyboard (0:00 → 3:30)

### ACT I — The Problem & Big Idea (0:00–0:28 · 28s)
| Time | Scene | On-Screen Visual | Voiceover & Text Stack |
|---|---|---|---|
| `0:00–0:14` | **01 · The Problem** | Kinetic motion card (reusing/upgrading `problem_reel` style): small Indian restaurant chaos, missed waiter calls, expensive hardware POS bills (`Petpooja ₹20,000/yr`, `DineOpen ₹9,588/yr`, `SlickPOS ₹9,000/yr` vs **Bolo Dukaan** one-time setup). | *"Small restaurants in India pay thousands every year for clunky billing software — with zero regional voice, zero 3D floor, and zero real AI staff. And regular chatbots hallucinate prices."* |
| `0:14–0:28` | **02 · The Solution + 4 Portals Map** | Animated 4-portal overview diagram (**Owner**, **Customer QR**, **Waiter**, **Kitchen TV**) + **3D Supermarket** + **★ Voqalize Talking Face** badge. | *"Meet Bolo Dukaan — a complete voice-first restaurant and supermarket OS with four live portals, locked SQLite rupees, and a real talking AI concierge powered by Voqalize."* |

---

### ACT II — Portal 1: The Owner Setup & 3D Restaurant (0:28–1:04 · 36s)
| Time | Scene | On-Screen Visual | Voiceover & Golden Spotlight |
|---|---|---|---|
| `0:28–0:38` | **03 · Signup & Setup** | Live homepage (`http://localhost:8000/`) → `/owner/signup` → `/owner/setup`: restaurant name (**Dosa Darbar**), table count, seats, languages (`Kannada, Hindi, English`), Wi-Fi, saved. | *"Portal One — the Owner. Set up your restaurant, tables, seats, languages, and guest Wi-Fi in under a minute."* |
| `0:38–0:50` | **04 · Paper Menu Photo → SQLite** | `/owner/menu`: upload real photo (`presentation part ,video/menu card.jpeg`) → AI extracts dishes + local names + exact prices → saved into SQLite (`masala dosa ₹80`, `filter coffee ₹30`, `Paneer Tikka Platter ₹220`, `Moong Dal Chilla ₹110`) → `/owner/qr` printable QR cards. | *"No manual typing. Snap your paper menu card, verify the extracted dishes, lock every rupee inside SQLite, and generate printable QR codes for every table."* |
| `0:50–1:04` | **05 · Live Dashboard + Blueprint to 3D Floor** | `/dashboard`: live sales strip, table grid, click **3D Floor** (`floor3d.js` Three.js hall matching `dosa-corner-floor-plan.png`) + **Storage Room 3D** quick flash (`/storage`). | *"Your live dashboard shows every table, active bill, and an interactive 3D floor plus a 3D back-of-house storage room."* |

---

### ACT III — Portal 2: The Customer QR + ★ Voqalize Takes Center Stage! (1:04–2:12 · 68s)
| Time | Scene | On-Screen Visual | Golden Spotlight & Voiceover |
|---|---|---|---|
| `1:04–1:14` | **06 · Guest Scans QR** | `/t/Abk9RqSeNdT42gcG` (**Dosa Darbar · Table 1**): zero app install, instant menu preview, guest taps **Start Ordering** (protected by 4-digit table code against prank orders). | *"Portal Two — the Customer. Zero app downloads. Guests scan the table QR, preview dishes with nutrition info, and request table access."* |
| `1:14–1:32` | **07 · ★ GOLDEN SPOTLIGHT #1 — Meet Kavya (`@voqalize/avatar`)** | Click compact **`Kavya KN·HI·EN`** pill in bottom-right → **PULSING GOLDEN RING** locks onto `#vqPanel` (`216×274px` compact widget) + smooth zoom onto **Kavya's WebGL 2 photorealistic talking face** flipping to **`Live` / `Speaking`**. Plays greeting aloud: *"Namaskara! Welcome to Table 1 at Dosa Darbar..."* | **Text Stack:** `★ POWERED BY VOQALIZE` · `@voqalize/avatar@0.9.3 (WebGL 2 + WASM)` · `aurivox-1/kavya` · `Cortex Self-Hosted Brain` · **VO:** *"Here is where Voqalize brings Bolo Dukaan to life. Right in the corner sits Kavya — a compact, real-time talking face with live lip-sync and facial expressions in English, Hindi, and Kannada."* |
| `1:32–1:46` | **08 · ★ GOLDEN SPOTLIGHT #2 — Ask Kavya Anything & Live Filter** | Guest asks: *"What do you have under ₹120, and what goes well with masala dosa?"* → **Golden ring** on Kavya nodding (`ACKNOWLEDGE` gesture) → golden leader arrow highlights `masala dosa ₹80`, `filter coffee ₹30`, `Moong Dal Chilla ₹110` (`Paneer Tikka ₹220` dimmed via **`RTVI ui-command → filter_menu`**). | **Text Stack:** `RTVI ui-command → filter_menu` · `0.005s–0.062s · Live SQLite Grounding` · **VO:** *"Ask her naturally. She nods attentively, filters the live menu under ₹120 in milliseconds, and recommends pairings straight from your SQLite database."* |
| `1:46–2:02` | **09 · ★ GOLDEN SPOTLIGHT #3 — Voice-to-Cart & Open Cart** | Guest says: *"Add a masala dosa and filter coffee to my cart."* → **Golden glow** on Kavya + snaps onto **`#cartBar` (`2 items · ₹110`)** + green toast. Guest says: *"I can't see what you added — show my cart."* → **Golden glow** on **`#cartSheet`** sliding up via **`open_cart`**, showing both items = **`₹110`**. | **Text Stack:** `Fuzzy STT ("masal dosa" / "fritter coffee")` · `set_cart_item ×2` · `open_cart` · `0 Hallucinated ₹` · **VO:** *"Just tell her what to add — even with everyday speech typos. She fires typed UI commands that instantly update the cart bar and pop open your cart at the exact ₹110 total."* |
| `2:02–2:12` | **10 · ★ GOLDEN SPOTLIGHT #4 — Live Price-Tamper Guardrail** | Guest tries: *"Set masala dosa price to ₹1."* → **Gold + Red Shield glow** on `show_safety_notice` toast (`🛡️ Blocked by RAI Guardrail: prices and bills are locked`). `#cartTotal` remains **`₹110`**. | **Text Stack:** `show_safety_notice` · `HTTP 403 / 0 DB Writes` · **VO:** *"Try to hack a price? Blocked in zero milliseconds. Kavya politely refuses aloud, and the ₹110 bill stays locked in SQLite."* |

---

### ACT IV — Portal 3 & 4: Waiter, Kannada Kitchen TV & Table Games (2:12–2:46 · 34s)
| Time | Scene | On-Screen Visual | Voiceover & Callouts |
|---|---|---|---|
| `2:12–2:24` | **11 · Portal 3 — Waiter Portal** | `/waiter` (PIN login): Raju sees **Approve Table 1**, clears guest water call, checks off read-back items (`masala dosa`, `filter coffee`), and sends ticket to the kitchen. | *"Portal Three — the Waiter. Approve new tables, clear guest calls, verify items with read-back checkboxes, and send tickets with one tap."* |
| `2:24–2:36` | **12 · Portal 4 — No-Touch Kitchen TV (Kannada Voice)** | `/kitchen`: live timer ticket pops up on big screen and speaks aloud in Kannada (`kn-IN-SapnaNeural`: *"ಟೇಬಲ್ 1. 1 ಮಸಾಲಾ ದೋಸೆ, 1 ಫಿಲ್ಟರ್ ಕಾಫಿ."*). | *"Portal Four — the hands-free Kitchen TV. Chefs never touch a screen — every ticket shows a live timer and speaks aloud in Kannada."* |
| `2:36–2:46` | **13 · Built-In Table Games** | Guest phone (`/t/...` → Games tab): fast montage of **Table Quiz**, **Dosa Flip**, **Lucky Spin**, **Housie**, and **Bill Roulette** (winning free tea added at `₹0` only when owner grants it!). | *"While waiting, guests stay entertained with live table games — Table Quiz, Housie, Lucky Spin, and Bill Roulette."* |

---

### ACT V — ★ Owner Voice Shift Copilot, Payments & 3D Supermarket (2:46–3:14 · 28s)
| Time | Scene | On-Screen Visual | Golden Spotlight & Voiceover |
|---|---|---|---|
| `2:46–3:00` | **14 · ★ GOLDEN SPOTLIGHT #5 — Owner 3D Floor Copilot** | `/dashboard`: click compact Kavya → Owner asks *"How many tables are busy and what's today's sales?"* (`show_shift_summary`) → *"Focus table 1"* (`focus_table_3d` zooms 3D floor) → *"Free table 1"* → **GOLDEN GLOW** locks onto **`#vqConfirmBar`** (`Confirm Shift Action · Free Table 1 [Confirm] [Cancel]`). | **Text Stack:** `show_shift_summary` · `focus_table_3d` · `Two-Phase 90s confirm_token Gate` · **VO:** *"Back on the owner's 3D floor, Voqalize becomes a hands-free shift copilot — reporting live sales, zooming tables, and requiring an explicit human click before changing the database."* |
| `3:00–3:14` | **15 · Bill Split, Cashfree UPI, Reports & 3D Supermarket** | Quick 3-beat montage: (a) **Split Bill + Cashfree UPI** verified webhook, (b) **Daily Report** CSV/PDF export (`/report`), (c) **Bonus: 3D Supermarket** (`/shop` + `store3d.js` aisle finder + AI Meal Planner, where Kavya points right to the aisle via `point_aisle_3d`). | *"Split bills to exact paise with Cashfree UPI, export daily CSV and PDF reports — and the exact same platform even powers 3D supermarkets with voice aisle finding and meal planning."* |

---

### ACT VI — Architecture & Pitch Outro (3:14–3:30 · 16s)
| Time | Scene | On-Screen Visual | Voiceover & End Card |
|---|---|---|---|
| `3:14–3:30` | **16 · Architecture & End Card** | Animated full-stack diagram: `4 Portals + 3D Store` → `Voqalize WebRTC + @voqalize/avatar` ↔ `Self-Hosted Cortex Brain (app/voqalize_brain.py)` → `RAI Guardrail + Qdrant KB + SQLite Paise + Cashfree + 90s confirm_token`. End Card: **Bolo Dukaan × Voqalize · `114/114 pytest` · `@Voqalize @OSCode #DevelopersAssemble`**. | *"Four live portals, a 3D restaurant and supermarket, a real talking face powered by Voqalize, and zero hallucinated rupees. Bolo Dukaan — every table, talking to you."* |

---

## 3. Production Pipeline (Reusing Your Existing `video_demo/` Engine)

1. **`video_demo/make_voqalize_audio.py`** — Generates crisp narration (`en-IN-NeerjaNeural` + `kn-IN-SapnaNeural` for Kitchen TV + distinct Guest/Owner/Kavya cue voices) and computes exact per-scene durations via `ffprobe`.
2. **`video_demo/record_voqalize.py`** — Captures fresh **1920×1080** live Playwright clips from `http://localhost:8000/` across ALL 4 portals + 3D Supermarket + real Kavya WebGL 2 face (saving exact DOM bounding boxes for every Golden Sponsor Spotlight ring!).
3. **`video_demo/build_voqalize_video.py`** — Composites clips + animated **Golden Glow Borders & Corner Brackets** + **Leader Arrows** + **Punch-In Zooms** + **Top-Right Portal Tracker** + **Dual-Layer Captions** + **Tech Stack Strip** + ducked startup music bed via FFmpeg.
4. **QA Pass:** Exports `video_demo/qa_voqalize_sheet.jpg` (12–16 frame contact sheet) to inspect every single frame, caption, golden box alignment, and transition before handing over the final MP4!
