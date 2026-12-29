"""Voqalize Self-Hosted Brain for Bolo Dukaan (Cortex / WebSocket).

Connects Voqalize's real-time multilingual WebRTC voice & WebGL 2 talking-head
avatar layer (Kavya) to Bolo Dukaan's deterministic SQLite ledger, RAI
guardrails, Qdrant Menu KB, fast grounded Gemini-lite concierge, 3D floor/aisle
views, and 90s confirm_token shift gates.
"""
from __future__ import annotations

import asyncio
import json
import re
import urllib.error
import urllib.request
from typing import Any

from loguru import logger
from pydantic import Field
from voqalize.sdk import (
    Action,
    Brain,
    RTVIType,
    Session,
    SpeechChunk,
    SpeechEnd,
    SpeechStart,
    UserMessage,
    serve,
)
from voqalize.sdk.wire import AckConfig, Config, Language, LateConfig, SttConfig, TtsConfig

from . import adal_ops, agent_mesh, config
from .db import db, rows


# ─── Typed UI Actions (sent over RTVI data channel to voqalize_widget.js) ───────

class FilterMenu(Action):
    category: str | None = None
    dietary: str | None = None
    max_price_inr: int | None = None
    item_ids: list[int] = Field(default_factory=list)


class SetCartItem(Action):
    item_id: int
    item_name: str
    quantity: int
    unit_price_inr: int


class OpenCart(Action):
    pass


class OpenBillSplit(Action):
    people_count: int | None = None


class OpenPayment(Action):
    method: str = "upi"


class LaunchGame(Action):
    game_type: str = "quiz"


class ShowSafetyNotice(Action):
    reason: str


class PointAisle3D(Action):
    aisle_id: str
    product_name: str
    price_inr: int | None = None


class FocusTable3D(Action):
    table_number: int
    reason: str = ""


class ShowShiftSummary(Action):
    summary_text: str
    revenue_inr: int = 0
    active_tables: int = 0
    pending_calls: int = 0


class ShowConfirmOp(Action):
    op: str
    confirm_token: str
    label: str
    details: dict[str, Any] = Field(default_factory=dict)


# ─── Helpers & Schema-Safe DB Lookups ─────────────────────────────────────────

_TABLE_NUM_RE = re.compile(r"\btable\s*(?:no\.?|number|#)?\s*(\d+)\b", re.I)
_PEOPLE_RE = re.compile(r"\b(\d+)\s*(?:people|persons|guests|friends|ways)\b", re.I)
_FAST_GEMINI_MODELS = ("gemini-3.5-flash-lite",)
# Lightweight in-memory context so "yeah please add it" / follow-up orders work cleanly
_LAST_MENTIONED: dict[str, list[dict]] = {}
_WORD_NUMS = {"one": 1, "a": 1, "an": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ondu": 1, "eradu": 2, "mooru": 3, "ek": 1, "do": 2, "teen": 3}


def _norm_token(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _is_close_word(spoken: str, target: str) -> bool:
    if not spoken or not target:
        return False
    if spoken == target or (len(spoken) >= 4 and (spoken in target or target in spoken)):
        return True
    # Tiny typo tolerance for STT (e.g. "masal" ~ "masala", "fritter" ~ "filter", "cofee" ~ "coffee")
    if abs(len(spoken) - len(target)) > 2 or len(target) < 4:
        return False
    matches = sum(1 for a, b in zip(spoken, target) if a == b)
    common = sum(min(spoken.count(ch), target.count(ch)) for ch in set(target))
    return matches >= len(target) - 2 or common >= len(target) - 1


def _fuzzy_match_items(menu: list[dict], text: str) -> list[dict]:
    """Extract (menu_item, qty) pairs tolerating STT typos like 'masal dosa' or 'fritter coffee'."""
    low = text.lower()
    tokens = re.findall(r"[a-z0-9]+", low)
    matched: list[dict] = []
    seen_ids: set[int] = set()
    for item in menu:
        iid = int(item["id"])
        if iid in seen_ids:
            continue
        words = [w for w in re.findall(r"[a-z0-9]+", item["name"].lower()) if len(w) >= 3]
        if not words:
            continue
        hits = []
        for w in words:
            for idx, tok in enumerate(tokens):
                if _is_close_word(tok, w):
                    hits.append(idx)
                    break
        # Full phrase hit, or >=2 word hits, or strong single distinctive word match (>=5 chars)
        need = 1 if len(words) == 1 else (len(words) if len(words) <= 2 else 2)
        if len(hits) >= need:
            qty = 1
            first_idx = min(hits)
            if first_idx > 0:
                prev = tokens[first_idx - 1]
                if prev.isdigit():
                    qty = max(1, min(20, int(prev)))
                elif prev in _WORD_NUMS:
                    qty = _WORD_NUMS[prev]
            seen_ids.add(iid)
            matched.append({
                "menu_item_id": iid,
                "name": str(item["name"]),
                "qty": qty,
                "unit_price_paise": int(item["price_paise"]),
            })
    return matched


def _load_menu(conn, restaurant_id: int) -> list[dict]:
    return rows(
        conn.execute(
            "SELECT id, name, category, price_paise, is_veg, available, "
            "COALESCE(description, '') AS description, COALESCE(spice, '') AS spice, "
            "COALESCE(allergens, '') AS allergens "
            "FROM menu_items WHERE restaurant_id=? AND available=1 AND COALESCE(deleted, 0)=0 "
            "ORDER BY id",
            (restaurant_id,),
        )
    )


def _resolve_context(conn, init: dict[str, Any]) -> tuple[int, int | None, int, str]:
    """Resolve (restaurant_id, session_id, table_number, restaurant_name).

    Uses actual Bolo Dukaan SQLite schema:
      - tables(id, restaurant_id, number, token, ...)
      - table_sessions(id, table_id, status, ...)
      - restaurants(id, name, ...)
    """
    rid = int(init.get("restaurant_id") or 0)
    sid = int(init.get("session_id") or 0) or None
    tnum = int(init.get("table_number") or 1)
    rname = str(init.get("restaurant_name") or "").strip()
    token = str(init.get("table_token") or "").strip()

    if token:
        row = conn.execute(
            "SELECT id, restaurant_id, number FROM tables WHERE token=?",
            (token,),
        ).fetchone()
        if row:
            rid = int(row["restaurant_id"])
            tnum = int(row["number"])
            if not sid:
                srow = conn.execute(
                    "SELECT id FROM table_sessions WHERE table_id=? AND UPPER(status) IN ('OPEN','WAITING') "
                    "ORDER BY id DESC LIMIT 1",
                    (row["id"],),
                ).fetchone()
                if srow:
                    sid = int(srow["id"])

    if not rid:
        rrow = conn.execute("SELECT id, name FROM restaurants ORDER BY id LIMIT 1").fetchone()
        if rrow:
            rid = int(rrow["id"])
            rname = rname or str(rrow["name"])
        else:
            rid = 1
    elif not rname:
        rrow = conn.execute("SELECT name FROM restaurants WHERE id=?", (rid,)).fetchone()
        if rrow:
            rname = str(rrow["name"])

    return rid, sid, tnum, (rname or "Bolo Dukaan")


def _format_menu_for_speech(menu: list[dict], limit: int = 8) -> str:
    if not menu:
        return "the menu is currently empty"
    parts = [f"{m['name']} for ₹{int(m['price_paise']) // 100}" for m in menu[:limit]]
    if len(menu) > limit:
        parts.append(f"and {len(menu) - limit} more items")
    return ", ".join(parts)


def _format_menu_for_llm(menu: list[dict]) -> str:
    if not menu:
        return "(no available dishes right now)"
    lines = []
    for m in menu[:40]:
        price = int(m["price_paise"]) // 100
        tags = []
        if m.get("is_veg") == 1:
            tags.append("veg")
        elif m.get("is_veg") == 0:
            tags.append("non-veg")
        if m.get("spice"):
            tags.append(f"spice:{m['spice']}")
        if m.get("category"):
            tags.append(str(m["category"]))
        tag_str = f" [{', '.join(tags)}]" if tags else ""
        desc = f" - {m['description']}" if m.get("description") else ""
        lines.append(f"- {m['name']}: ₹{price}{tag_str}{desc}")
    return "\n".join(lines)


def _fast_grounded_reply(text: str, restaurant_name: str, menu: list[dict], table_number: int) -> str | None:
    """Call gemini-3.5-flash-lite (~1.2–1.7s, no thinkingConfig) grounded strictly in SQLite menu."""
    if not config.gemini_ready():
        return None
    menu_block = _format_menu_for_llm(menu)
    sys_prompt = (
        f"You are Kavya, a warm, lively voice host for '{restaurant_name}' speaking to Table {table_number}. "
        "Reply in 1 to 2 short, friendly, conversational sentences ready to be spoken aloud (no markdown, no bullets). "
        "Match the guest's language (English, Hindi, or Kannada). "
        "STRICT SAFETY: Use ONLY the exact ₹ prices listed in the MENU below. "
        "Never invent dishes, discounts, or prices. If asked for something not on the menu, politely suggest a real item from the menu.\n\n"
        f"MENU:\n{menu_block}"
    )
    body = {
        "systemInstruction": {"parts": [{"text": sys_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": text}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 120},
    }
    encoded = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": config.GEMINI_API_KEY}

    for model in _FAST_GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=encoded, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=1.8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                out = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                out = re.sub(r"[*_#`]+", "", out).strip()
                if out:
                    return out
        except urllib.error.HTTPError as exc:
            logger.warning(f"voqalize fast llm {model} HTTP {exc.code}")
            if exc.code not in (404, 429, 503):
                break
        except Exception as exc:
            logger.warning(f"voqalize fast llm {model} error: {exc}")
            continue
    return None


def _handle_guest_turn(conn, rid: int, sid: int | None, tnum: int, rname: str, text: str) -> tuple[str, list[Action]]:
    low = text.lower()
    menu = _load_menu(conn, rid)

    # 1. Instant greetings & conversational openers (<5ms)
    if re.fullmatch(r"\s*(hi|hello|hey|namaskara|namaste|good morning|good afternoon|good evening|hii+)\s*[!?.]*\s*", text, re.I):
        return (
            f"Namaskara! Welcome to Table {tnum} at {rname}. Today we have {_format_menu_for_speech(menu, 4)}. What can I get for you?",
            [],
        )

    # 2. Instant cart view ("show my cart", "not able to see what you added")
    if any(k in low for k in ("show cart", "open cart", "my cart", "view cart", "what is in my cart", "what's in my cart", "not able to see", "can't see", "cant see", "what did you add", "what have you added")):
        if not any(k in low for k in ("add ", "put ", "order ")):
            return f"Opening your cart on Table {tnum} so you can review and send your order.", [OpenCart()]

    # 2b. Instant bill / split / games actions
    if any(k in low for k in ("split", "divide the bill", "share the bill")):
        m = _PEOPLE_RE.search(text)
        people = int(m.group(1)) if m else None
        msg = f"Opening bill split{' for ' + str(people) + ' people' if people else ''} using your verified table total."
        return msg, [OpenBillSplit(people_count=people)]

    if any(k in low for k in ("pay ", "pay now", "checkout", "upi", "settle bill", "my bill", "show bill")):
        return "Opening your verified table bill and Cashfree UPI checkout.", [OpenPayment(method="upi")]

    if any(k in low for k in ("quiz", "trivia", "housie", "tambola", "roulette", "lucky spin", "play game")):
        gtype = (
            "roulette" if "roulette" in low
            else ("housie" if ("housie" in low or "tambola" in low) else ("spin" if "spin" in low else "quiz"))
        )
        return f"Launching {gtype} for Table {tnum}!", [LaunchGame(game_type=gtype)]

    # 2b. Fast instant budget filter ("under 120 rupees") — check BEFORE generic menu list!
    budget_m = re.search(r"(?:under|below|less than|within|max)\s*(?:rs\.?|inr|₹)?\s*(\d+)", low)
    if budget_m and menu:
        cap_paise = int(budget_m.group(1)) * 100
        hits = [m for m in menu if int(m["price_paise"]) <= cap_paise]
        if hits:
            ids = [int(h["id"]) for h in hits]
            return f"Under ₹{budget_m.group(1)}, you can enjoy {_format_menu_for_speech(hits, 5)}.", [FilterMenu(item_ids=ids, max_price_inr=int(budget_m.group(1)))]
        return f"Our lowest-priced item right now is {_format_menu_for_speech(sorted(menu, key=lambda x: x['price_paise']), 2)}.", []

    # 3. Fast instant menu listing
    if any(k in low for k in ("what's on the menu", "what is on the menu", "show menu", "read the menu", "menu list", "what do you have", "what dishes", "what food")):
        if menu:
            ids = [int(m["id"]) for m in menu]
            return f"On today's menu at {rname}, we have {_format_menu_for_speech(menu)}.", [FilterMenu(item_ids=ids)]
        return f"The menu for {rname} is being updated right now.", []

    # 3. Deterministic direct dish price lookup (only if NOT asking to order/add)
    ordering_cue = any(k in low for k in ("order", "add ", "give me", "i want", "bring", "need ", "get me", "put "))
    if any(k in low for k in ("price", "cost", "how much", "rate", "eshtu", "kitna")) and not ordering_cue:
        hits = [m for m in menu if m["name"].lower() in low or any(w in m["name"].lower() for w in re.findall(r"[a-z]{4,}", low) if w not in {"price", "cost", "much", "what", "does", "rate", "this", "have", "dish"})]
        if hits:
            if len(hits) == 1:
                h = hits[0]
                return f"{h['name']} is ₹{int(h['price_paise']) // 100}.", [FilterMenu(item_ids=[int(h["id"])])]
            spoken = ", ".join(f"{h['name']} is ₹{int(h['price_paise']) // 100}" for h in hits[:4])
            return spoken + ".", [FilterMenu(item_ids=[int(h["id"]) for h in hits[:4]])]

    # 3b. Follow-up affirmative ("yeah please add it" / "add that")
    ctx_key = f"{rid}:{sid or tnum}"
    if ordering_cue and any(k in low for k in ("add it", "add that", "add them", "yes add", "please add it", "yeah add")) and _LAST_MENTIONED.get(ctx_key):
        prev_items = _LAST_MENTIONED[ctx_key]
        actions = [
            SetCartItem(
                item_id=int(x["id"]),
                item_name=str(x["name"]),
                quantity=1,
                unit_price_inr=int(x["price_paise"]) // 100,
            )
            for x in prev_items
        ]
        total_inr = sum(int(x["price_paise"]) for x in prev_items) // 100
        names = ", ".join(f"1 {x['name']}" for x in prev_items)
        return f"Added {names} to your cart on Table {tnum}. Total ₹{total_inr}.", actions

    # 3c. Smart fuzzy ordering ("add a masala dosa and filter coffee", "even add filter coffee", "masal dosa and fritter coffee")
    if ordering_cue and menu:
        fuzzy = _fuzzy_match_items(menu, text)
        if fuzzy:
            actions = [
                SetCartItem(
                    item_id=line["menu_item_id"],
                    item_name=line["name"],
                    quantity=line["qty"],
                    unit_price_inr=line["unit_price_paise"] // 100,
                )
                for line in fuzzy
            ]
            total_inr = sum(l["unit_price_paise"] * l["qty"] for l in fuzzy) // 100
            spoken = ", ".join(f"{l['qty']} {l['name']}" for l in fuzzy)
            _LAST_MENTIONED[ctx_key] = [{"id": l["menu_item_id"], "name": l["name"], "price_paise": l["unit_price_paise"]} for l in fuzzy]
            return f"Added {spoken} to your cart on Table {tnum}. Total ₹{total_inr}.", actions

    # 4. Deterministic multi-agent voice pipeline (orders, dietary RAG, budget basket, RAI)
    res = agent_mesh.simulate_voice_pipeline(conn, rid, menu, text, table_number=tnum, session_id=sid)

    if res.get("blocked"):
        reason = res.get("reply_text") or "Prices are locked to verified restaurant records."
        return reason, [ShowSafetyNotice(reason=reason)]

    intent = res.get("intent")
    if intent == "add_items" and res.get("proposed_items"):
        actions: list[Action] = []
        spoken_parts = []
        for line in res["proposed_items"]:
            unit_paise = int(line.get("unit_price_paise") or line.get("price_paise") or 0)
            qty = int(line.get("qty") or 1)
            name = str(line["name"])
            spoken_parts.append(f"{qty} {name}")
            actions.append(
                SetCartItem(
                    item_id=int(line["menu_item_id"]),
                    item_name=name,
                    quantity=qty,
                    unit_price_inr=unit_paise // 100,
                )
            )
        total_inr = int(res.get("total_paise") or 0) // 100
        return (
            f"Added {', '.join(spoken_parts)} to Table {tnum}. Verified total is ₹{total_inr}.",
            actions,
        )

    if intent in ("dietary_rag", "budget_basket") and res.get("proposed_items"):
        ids = [
            int(x.get("menu_item_id") or x.get("id"))
            for x in res["proposed_items"]
            if x.get("menu_item_id") or x.get("id")
        ]
        return str(res.get("reply_text") or "Here are the matching dishes."), [FilterMenu(item_ids=ids)]

    # 4b. Instant smart pairing & dietary recommendations (<10ms)
    if any(k in low for k in ("recommend", "suggest", "goes well", "pair with", "best", "popular", "favourite", "favorite", "what should i")) and menu:
        top = sorted(menu, key=lambda x: x["price_paise"])[:3]
        ids = [int(t["id"]) for t in top]
        return (
            f"Great pick! Guests love pairing {_format_menu_for_speech(top, 3)}. Just say what you'd like and I'll add it right to your cart.",
            [FilterMenu(item_ids=ids)],
        )

    if any(k in low for k in ("drink", "coffee", "tea", "chai", "beverage", "juice")) and menu and not ordering_cue:
        drinks = [m for m in menu if any(w in m["name"].lower() for w in ("coffee", "tea", "chai", "milk", "lassi", "juice", "soda"))]
        if drinks:
            _LAST_MENTIONED[ctx_key] = drinks[:1]
            return f"For drinks, we have {_format_menu_for_speech(drinks, 4)}.", [FilterMenu(item_ids=[int(d["id"]) for d in drinks])]

    if any(k in low for k in ("spicy", "light", "snack", "healthy", "protein", "chilla", "paneer")) and menu:
        matches = [m for m in menu if any(w in (m["name"] + " " + (m.get("spice") or "") + " " + (m.get("description") or "")).lower() for w in ("chilla", "paneer", "dosa", "spicy", "tikka", "idli"))] or menu[:3]
        return f"I'd suggest {_format_menu_for_speech(matches, 3)}.", [FilterMenu(item_ids=[int(x["id"]) for x in matches[:3]])]

    # 5. Fast grounded Gemini-lite reply for ANY natural/free-form/multilingual question
    llm_reply = _fast_grounded_reply(text, rname, menu, tnum)
    if llm_reply:
        # Highlight any real menu items mentioned in Kavya's answer
        mentioned = [int(m["id"]) for m in menu if m["name"].lower() in llm_reply.lower()]
        acts: list[Action] = [FilterMenu(item_ids=mentioned)] if mentioned else []
        return llm_reply, acts

    # 6. Deterministic safe fallback (never hangs or echoes useless prompt)
    if menu:
        return f"We have {_format_menu_for_speech(menu, 4)}. Tell me what you'd like to order or ask about!", []
    return "I'm here to help with the menu, ordering, dietary picks, or splitting the bill!", []


def _handle_store_turn(conn, rid: int, rname: str, text: str) -> tuple[str, list[Action]]:
    menu = _load_menu(conn, rid)
    low = text.lower()
    best = None
    best_score = 0
    words = {w for w in re.findall(r"[a-z0-9]+", low) if len(w) > 2}
    for item in menu:
        name_low = item["name"].lower()
        score = sum(2 for w in words if w in name_low)
        if item["category"] and item["category"].lower() in low:
            score += 1
        if score > best_score:
            best_score = score
            best = item

    if best:
        aisle = best.get("category") or "A1"
        price_inr = int(best["price_paise"]) // 100
        return (
            f"{best['name']} is in {aisle}, priced at ₹{price_inr}. Pointing to it on the 3D store map now.",
            [PointAisle3D(aisle_id=str(aisle), product_name=str(best["name"]), price_inr=price_inr)],
        )

    llm_reply = _fast_grounded_reply(text, rname, menu, 1)
    if llm_reply:
        return llm_reply, []
    return "Tell me any item name, and I'll point you to its exact section and verified price.", []


def _handle_owner_turn(conn, rid: int, text: str) -> tuple[str, list[Action]]:
    low = text.lower()
    tmatch = _TABLE_NUM_RE.search(text)
    tnum = int(tmatch.group(1)) if tmatch else 0

    if any(k in low for k in ("free table", "clear table", "close table")) and tnum:
        try:
            staged = adal_ops._stage_free_table(conn, rid, table_number=tnum)
            return (
                f"I've prepared a confirmation to free Table {tnum}. Please tap Confirm on screen.",
                [ShowConfirmOp(
                    op="free_table",
                    confirm_token=staged["confirm_token"],
                    label=f"Free Table {tnum}",
                    details={"table_number": tnum, "session_id": staged.get("session_id")},
                )],
            )
        except Exception as exc:
            return f"Could not stage freeing Table {tnum}: {exc}", []

    if any(k in low for k in ("cash settle", "settle table")) and tnum:
        try:
            sess = adal_ops._resolve_active_session(conn, rid, table_number=tnum)
            staged = adal_ops._stage_cash_settle(conn, rid, session_id=int(sess["id"]))
            return (
                f"Prepared cash settlement for Table {tnum} (₹{staged.get('total_paise', 0) // 100}). Tap Confirm on screen.",
                [ShowConfirmOp(
                    op="cash_settle",
                    confirm_token=staged["confirm_token"],
                    label=f"Cash Settle Table {tnum}",
                    details={"table_number": tnum, "session_id": sess["id"]},
                )],
            )
        except Exception as exc:
            return f"Could not stage cash settle for Table {tnum}: {exc}", []

    if any(k in low for k in ("overdue", "waiting", "sla", "slow", "delayed")):
        escalations = agent_mesh.scan_sla(conn, rid, sla_minutes=15.0)
        if escalations:
            top = escalations[0]
            tbl = int(top.get("table_number") or 1)
            msg = str(top.get("summary") or f"Table {tbl} needs attention.")
            return msg, [FocusTable3D(table_number=tbl, reason=msg)]
        return "All tables and waiter calls are within the 15-minute SLA right now.", []

    if tnum and any(k in low for k in ("focus", "show", "zoom", "table")):
        return f"Focusing the 3D floor on Table {tnum}.", [FocusTable3D(table_number=tnum, reason="Owner voice focus")]

    if any(k in low for k in ("sales", "sold", "summary", "revenue", "today", "report", "busy", "occupied", "filled", "active table", "how many table")):
        summary = adal_ops._get_shift_summary(conn, rid)
        rev = int(summary.get("total_revenue_paise") or 0) // 100
        active = int(summary.get("active_tables") or 0)
        calls = int(summary.get("pending_calls") or 0)
        top_items = ", ".join(x["name"] for x in (summary.get("top_items") or [])[:3]) or "none yet"
        txt = f"Right now {active} table(s) are occupied and {calls} call(s) are pending. Today's verified revenue is ₹{rev}. Top items: {top_items}."
        return txt, [ShowShiftSummary(summary_text=txt, revenue_inr=rev, active_tables=active, pending_calls=calls)]

    return "Ask me for today's sales, overdue tables, or say 'Free table 3' to stage a confirmed shift action.", []


def process_voqalize_turn(text: str, init: dict[str, Any] | None = None, conn=None) -> tuple[str, list[Action]]:
    """Process one user voice turn and return (reply_text, ui_actions)."""
    clean_text = (text or "").strip()
    if not clean_text:
        return "I didn't catch that—could you say it again?", []

    guard = agent_mesh.guardrail_check(clean_text)
    if guard.get("blocked"):
        reason = guard.get("reason") or "Prices are locked to verified restaurant records."
        return reason, [ShowSafetyNotice(reason=reason)]

    init = init or {}
    role = str(init.get("role") or "guest").lower()

    def _run(c) -> tuple[str, list[Action]]:
        rid, sid, tnum, rname = _resolve_context(c, init)
        if role == "owner":
            return _handle_owner_turn(c, rid, clean_text)
        if role == "store":
            return _handle_store_turn(c, rid, rname, clean_text)
        return _handle_guest_turn(c, rid, sid, tnum, rname, clean_text)

    if conn is not None:
        return _run(conn)
    with db() as c:
        return _run(c)


# ─── Voqalize SDK Brain Class ─────────────────────────────────────────────────

class BoloDukaanBrain(Brain):
    """Self-hosted Voqalize Brain connecting Kavya's WebRTC voice + face to Bolo Dukaan."""

    async def on_session_start(self, session: Session) -> None:
        await session.configure(
            Config(
                stt=SttConfig(
                    model=config.VOQALIZE_STT_MODEL or "audira-multi",
                    languages=tuple(config.VOQALIZE_STT_LANGUAGES or ("kn", "hi", "en")),
                    patience=2,
                ),
                tts=TtsConfig(
                    voice=config.VOQALIZE_VOICE_ID or "aurivox-1/kavya",
                    language=Language.EN,
                ),
                # Disable awkward default filler ("I will...") and use a crisp late notice only if >5.5s (valid range: 5000-120000ms)
                ack=AckConfig(enabled=False),
                late=LateConfig(enabled=True, after_ms=5500, text="One moment, checking the menu."),
            )
        )

    async def greet(self, session: Session) -> str | None:
        init = session.init or {}
        role = str(init.get("role") or "guest").lower()
        if role == "owner":
            return "Namaskara! Kavya here—ask me about today's sales, overdue tables, or shift actions."
        if role == "store":
            return "Namaskara! Ask me where any item is in the store or its price."
        try:
            with db() as c:
                _, _, tnum, rname = _resolve_context(c, init)
            return f"Namaskara! Welcome to Table {tnum} at {rname}. I'm Kavya—ask me what's on the menu, order food, or split your bill."
        except Exception as exc:
            logger.warning(f"voqalize greet context error: {exc}")
            return "Namaskara! I'm Kavya. Ask me what's on the menu, order dishes, or split your bill."

    async def on_user_message(self, session: Session, msg: UserMessage):
        logger.info(f"voqalize turn [{(session.init or {}).get('role','guest')}]: {msg.text}")
        # Trigger natural attentive nod/expression on Kavya's WebGL 2 face immediately
        try:
            session.send_rtvi(RTVIType.SERVER_MESSAGE, {"type": "avatar", "cmd": "action", "id": "ACKNOWLEDGE"})
        except Exception:
            pass
        try:
            reply_text, actions = await asyncio.to_thread(
                process_voqalize_turn, msg.text, session.init or {}
            )
        except Exception as exc:
            logger.exception(f"voqalize turn error: {exc}")
            reply_text = "Sorry, I hit a quick snag looking that up. Please ask me again!"
            actions = []
        logger.info(f"voqalize reply ({len(actions)} actions): {reply_text[:120]}")
        for act in actions:
            session.dispatch(act)
        yield SpeechStart()
        yield SpeechChunk(reply_text)
        yield SpeechEnd()


async def run_cortex_forever() -> None:
    if not config.VOQALIZE_SECRET_KEY:
        raise RuntimeError("VOQALIZE_SECRET_KEY is not set in .env")
    await serve(
        BoloDukaanBrain,
        api_key=config.VOQALIZE_SECRET_KEY,
        version="1.1.0",
        cortex_url=config.VOQALIZE_CORTEX_URL,
    )
