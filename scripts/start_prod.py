"""Production launcher for 24/7 single-container deploys (Railway / Docker / Fly).

Runs BOTH:
  1. Bolo Dukaan web server (`run.py --no-browser`) bound to 0.0.0.0:$PORT
  2. Voqalize Cortex Brain daemon (`scripts/run_voqalize_brain.py`), when
     FEATURE_VOQALIZE=true and VOQALIZE_AGENT_ID + VOQALIZE_SECRET_KEY are set.

Sharing one container guarantees both processes read and write the exact same
persistent SQLite ledger at `/app/data/bolo_dukaan.db` (zero split-brain DB).
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config  # noqa: E402

_stopping = threading.Event()
_procs: list[subprocess.Popen] = []


def _supervise_brain() -> None:
    """Keep the outbound Cortex WebSocket brain alive with gentle backoff."""
    backoff = 3.0
    while not _stopping.is_set():
        print("[start_prod] Launching Voqalize Cortex Brain daemon...", flush=True)
        proc = subprocess.Popen(
            [sys.executable, str(ROOT / "scripts" / "run_voqalize_brain.py")],
            cwd=str(ROOT),
        )
        _procs.append(proc)
        started = time.monotonic()
        rc = proc.wait()
        if proc in _procs:
            _procs.remove(proc)
        if _stopping.is_set():
            return
        # Reset backoff if the brain stayed healthy for >60s
        if time.monotonic() - started > 60:
            backoff = 3.0
        print(
            f"[start_prod] Cortex Brain exited (code={rc}); restarting in {backoff:.0f}s...",
            flush=True,
        )
        _stopping.wait(backoff)
        backoff = min(backoff * 2, 30.0)


def _shutdown(signum, _frame) -> None:
    print(f"[start_prod] Caught signal {signum}; shutting down cleanly...", flush=True)
    _stopping.set()
    for p in list(_procs):
        try:
            p.terminate()
        except Exception:
            pass


def main() -> int:
    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    # Start Voqalize Cortex Brain worker only when credentials are configured
    brain_ready = bool(
        config.FEATURE_VOQALIZE
        and config.VOQALIZE_AGENT_ID
        and os.getenv("VOQALIZE_SECRET_KEY", "").strip()
    )
    if brain_ready:
        t = threading.Thread(target=_supervise_brain, name="voqalize-brain", daemon=True)
        t.start()
    else:
        print(
            "[start_prod] Voqalize Cortex Brain disabled "
            "(set FEATURE_VOQALIZE=true, VOQALIZE_AGENT_ID, VOQALIZE_SECRET_KEY to enable).",
            flush=True,
        )

    port = os.getenv("PORT", "8000")
    print(f"[start_prod] Launching Bolo Dukaan web server on 0.0.0.0:{port}...", flush=True)
    web = subprocess.Popen(
        [sys.executable, str(ROOT / "run.py"), "--no-browser", "--port", str(port)],
        cwd=str(ROOT),
    )
    _procs.append(web)
    rc = web.wait()
    _stopping.set()
    for p in list(_procs):
        if p is not web:
            try:
                p.terminate()
            except Exception:
                pass
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
