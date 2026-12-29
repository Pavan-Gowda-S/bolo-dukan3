"""
Fix the two tiny QA issues caught in visual frame inspection:
  1. v4_11_kitchen.webm had Playwright's 800x600 gray-tile VP8 glitch!
     -> Capture 16 real full-resolution 1920x1080 live ticking frames from /kitchen/{token}
        (clock + Table 1 timer advance every second!) and encode cleanly at 30fps CFR.
  2. v4_06_guest_open.webm had 6.5s of white/blank initial load!
     -> Trim cleanly from t=7.0s (starts right on Table 1 welcome + 3D shapes + code entry!).
"""
import asyncio
import secrets
import subprocess
import sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import db as bddb

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips_v4"
FRAMES = HERE / "build_v4" / "kitchen_frames"
FRAMES.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:8000"
VP = {"width": 1920, "height": 1080}


def get_ktok():
    with bddb.db() as c:
        ktok = c.execute("SELECT kitchen_token FROM restaurants WHERE id=1").fetchone()[0]
        if not ktok or len(ktok) < 24:
            ktok = secrets.token_urlsafe(24)
            c.execute("UPDATE restaurants SET kitchen_token=? WHERE id=1", (ktok,))
            c.commit()
    return ktok


async def capture_kitchen_live():
    ktok = get_ktok()
    for f in FRAMES.glob("*.png"):
        f.unlink()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(viewport=VP, device_scale_factor=1)
        page = await ctx.new_page()
        await page.goto(f"{BASE}/kitchen/{ktok}", wait_until="domcontentloaded")
        await page.wait_for_timeout(1200)
        sb = page.locator("button:has-text('Start display')").first
        if await sb.count() > 0 and await sb.is_visible():
            await sb.click()
        await page.wait_for_timeout(1200)
        await page.add_style_tag(content="""
          .k-top { padding: 26px 48px !important; }
          .k-top h1 { font-size: 3.1rem !important; }
          .k-stat { font-size: 1.5rem !important; }
          .k-conn { font-size: 1.25rem !important; padding: 9px 20px !important; }
          .k-clock { font-size: 3.2rem !important; }
          .k-grid {
            display: flex !important;
            flex-wrap: wrap !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 36px !important;
            padding: 30px 48px 130px !important;
            height: calc(100dvh - 108px) !important;
          }
          .tk {
            width: min(1040px, 78vw) !important;
            padding: 46px 58px !important;
            border-radius: 34px !important;
            border-width: 5px !important;
            box-shadow: 0 0 0 10px rgba(46,230,166,0.16), 0 32px 80px -20px rgba(0,0,0,0.95) !important;
          }
          .tk-h { padding-bottom: 22px !important; margin-bottom: 22px !important; border-bottom-width: 3px !important; }
          .tk-t { font-size: 4.5rem !important; }
          .tk-t small { font-size: 1.65rem !important; margin-top: 8px !important; }
          .tk-time { font-size: 4.5rem !important; color: #2ee6a6 !important; }
          .tk-i { font-size: 3.2rem !important; padding: 14px 0 !important; gap: 26px !important; }
          .tk-i b { font-size: 3.8rem !important; min-width: 100px !important; }
          .tk-i small { font-size: 1.6rem !important; }
          .say {
            display: block !important;
            opacity: 1 !important;
            bottom: 42px !important;
            padding: 18px 38px !important;
            font-size: 2.0rem !important;
            border-width: 2px !important;
            background: rgba(255,193,69,0.20) !important;
            box-shadow: 0 0 36px rgba(255,193,69,0.35) !important;
          }
        """)
        await page.evaluate("""() => {
          const say = document.getElementById('say');
          if (say) {
            say.classList.remove('hidden');
            say.textContent = '🔊 ಟೇಬಲ್ 1: 1 ಮಸಾಲಾ ದೋಸೆ, 1 ಫಿಲ್ಟರ್ ಕಾಫಿ';
          }
        }""")
        # Capture 16 real 1-second ticks (full 1920x1080 PNGs — ZERO gray tile!)
        for i in range(16):
            await page.screenshot(path=str(FRAMES / f"k_{i:02d}.png"), full_page=False)
            await page.wait_for_timeout(1000)
        await browser.close()

    # Encode 16 live 1fps frames cleanly to a crisp 16.0s 30fps CFR MP4
    out_mp4 = OUT / "v4_11_kitchen_clean.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "1", "-i", str(FRAMES / "k_%02d.png"),
        "-vf", "fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30",
        str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"OK {out_mp4.name} ({out_mp4.stat().st_size // 1024} KB)")


def trim_guest_open():
    src = OUT / "v4_06_guest_open.webm"
    dst = OUT / "v4_06_guest_open_clean.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-ss", "7.0", "-i", str(src),
        "-vf", "fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30",
        str(dst),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"OK {dst.name} ({dst.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(capture_kitchen_live())
    trim_guest_open()
