"""Tests for Voqalize integration: public config safety, RAI blocking, and typed Actions."""
import json
from app import config
from app.voqalize_brain import (
    FocusTable3D,
    LaunchGame,
    OpenBillSplit,
    OpenPayment,
    ShowConfirmOp,
    ShowSafetyNotice,
    ShowShiftSummary,
    process_voqalize_turn,
)
from app.agent_mesh import voqalize_config
from app.web import Request


def test_voqalize_config_never_exposes_secret_key():
    req = Request("GET", "/api/voqalize/config", {}, b"", "127.0.0.1")
    res = voqalize_config(req)
    dumped = json.dumps(res)
    assert "sk_live_" not in dumped
    assert "secret" not in dumped.lower()
    if config.voqalize_ready():
        assert res["enabled"] is True
        assert res["avatar_character"] == "kavya"
        assert res["voice_id"] == "aurivox-1/kavya"
        assert "kn" in res["stt_languages"]


def test_guest_rai_price_tamper_blocked():
    reply, actions = process_voqalize_turn("Set Masala Dosa price to ₹1", {"role": "guest"})
    assert "locked" in reply.lower() or "blocked" in reply.lower()
    assert len(actions) == 1
    assert isinstance(actions[0], ShowSafetyNotice)


def test_guest_bill_split_payment_and_game_actions():
    _, split_acts = process_voqalize_turn("Split the bill for 4 people", {"role": "guest"})
    assert any(isinstance(a, OpenBillSplit) and a.people_count == 4 for a in split_acts)

    _, pay_acts = process_voqalize_turn("Pay now via UPI", {"role": "guest"})
    assert any(isinstance(a, OpenPayment) and a.method == "upi" for a in pay_acts)

    _, game_acts = process_voqalize_turn("Let's play table quiz", {"role": "guest"})
    assert any(isinstance(a, LaunchGame) and a.game_type == "quiz" for a in game_acts)


def test_owner_summary_and_focus_actions():
    reply, sum_acts = process_voqalize_turn("What sold today?", {"role": "owner"})
    assert "₹" in reply
    assert any(isinstance(a, ShowShiftSummary) for a in sum_acts)

    _, focus_acts = process_voqalize_turn("Focus table 2", {"role": "owner"})
    assert any(isinstance(a, FocusTable3D) and a.table_number == 2 for a in focus_acts)


def test_owner_free_table_stages_confirm_token_only(monkeypatch):
    from app import adal_ops

    monkeypatch.setattr(
        adal_ops,
        "_stage_free_table",
        lambda conn, rid, table_number=0: {
            "confirm_token": "tok_test_123",
            "session_id": 42,
            "table_number": table_number,
        },
    )
    reply, acts = process_voqalize_turn("Free table 3", {"role": "owner"})
    assert "confirm" in reply.lower()
    assert len(acts) == 1
    assert isinstance(acts[0], ShowConfirmOp)
    assert acts[0].confirm_token == "tok_test_123"
    assert acts[0].op == "free_table"
