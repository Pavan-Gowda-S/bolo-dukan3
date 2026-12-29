"""Run the Bolo Dukaan Voqalize Self-Hosted Brain via Cortex relay."""
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.voqalize_brain import run_cortex_forever


if __name__ == "__main__":
    print("Starting Bolo Dukaan Voqalize Brain (Cortex relay)...")
    asyncio.run(run_cortex_forever())
