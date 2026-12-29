"""
Recapture ONLY the 4 final polished 1920x1080 D3D11 live clips for Bolo Dukaan x Voqalize:
  1. v4_07_vq_popout.webm  (audio 14.74s -> wait for #vqStatus 'Live' + #vqAvatarMount canvas BEFORE pop-out!)
  2. v4_11_kitchen.webm    (audio 14.54s -> bold full-frame Kitchen TV ticket + Kannada spoken banner!)
  3. v4_12_games.webm      (audio 10.82s -> click visible #sMain button.open-games, show Games Hub + live Dosa Flip!)
  4. v4_13_owner_vq.webm   (audio 25.03s -> scroll down showing all Owner details, then live Kavya + 90s confirm_token!)

Also saves 4 verification PNGs so every clip can be visually checked before rebuilding.
"""
import asyncio
import secrets
import sys
import time
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import auth, db as bddb

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips_v4"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:8000"
TABLE_TOKEN = "Abk9RqSeNdT42gcG"
VP = {"width": 1920, "height": 1080}

POPOUT_JS = """(expand) => {
  let dim = document.getElementById('vqDemoDim');
  if (!dim) {
    dim = document.createElement('div');
    dim.id = 'vqDemoDim';
    dim.style.cssText = 'position:fixed;inset:0;z-index:940;background:radial-gradient(circle,rgba(255,183,3,0.16),rgba(6,3,14,0.78));opacity:0;pointer-events:none;transition:opacity 0.4s ease;';
    document.body.appendChild(dim);
  }
  let tag = document.getElementById('vqDemoTag');
  if (!tag) {
    tag = document.createElement('div');
    tag.id = 'vqDemoTag';
    tag.style.cssText = 'position:fixed;top:36px;left:50%;transform:translateX(-50%);z-index:960;padding:12px 30px;border-radius:999px;background:linear-gradient(135deg,#ffd166,#ffb703);color:#140b00;font:800 22px/1.2 "Plus Jakarta Sans",system-ui,sans-serif;box-shadow:0 0 36px rgba(255,209,102,0.8);opacity:0;pointer-events:none;transition:opacity 0.4s ease;';
    tag.textContent = '★ POWERED BY VOQALIZE · LIVE WEBGL 2 FACE & CORTEX BRAIN ★';
    document.body.appendChild(tag);
  }
  const p = document.getElementById('vqPanel');
  if (!p) return;
  p.style.transformOrigin = 'bottom right';
  p.style.willChange = 'transform';
  p.style.transition = 'transform 0.5s cubic-bezier(.22,1,.36,1), box-shadow 0.4s ease';
  if (expand) {
    dim.style.opacity = '1';
    tag.style.opacity = '1';
    p.style.transform = 'translate(-680px, -170px) scale(2.05)';
    p.style.border = '2px solid #ffd166';
    p.style.boxShadow = '0 0 42px rgba(255,183,3,0.75), 0 22px 54px rgba(0,0,0,0.85)';
  } else {
    dim.style.opacity = '0';
    tag.style.opacity = '0';
    p.style.transform = 'translate(0, 0) scale(1)';
    p.style.border = '1.5px solid #ffd166';
  }
}"""


def get_demo_state():
    with bddb.db() as c:
        ts = c.execute(
            "SELECT id, join_code FROM table_sessions WHERE table_id=1 ORDER BY id DESC LIMIT 1"
        ).fetchone()
        owner = c.execute("SELECT id FROM owners ORDER BY id LIMIT 1").fetchone()
        ocookie = auth.make_owner_cookie(int(owner["id"]))
        ktok = c.execute("SELECT kitchen_token FROM restaurants WHERE id=1").fetchone()[0]
        if not ktok or len(ktok) < 24:
            ktok = secrets.token_urlsafe(24)
            c.execute("UPDATE restaurants SET kitchen_token=? WHERE id=1", (ktok,))
            c.commit()
        orders = c.execute(
            "SELECT id, status FROM orders WHERE session_id=? ORDER BY id DESC",
            (int(ts["id"]),),
        ).fetchall()
        print(f"DB check: Table 1 session={ts['id']} join_code={ts['join_code']} orders={[dict(o) for o in orders]}")
    return ts["join_code"], ocookie, ktok


async def save(ctx, page, name: str):
    vp = await page.video.path()
    await ctx.close()
    tgt = OUT / name
    if tgt.exists():
        tgt.unlink()
    Path(vp).rename(tgt)
    print(f"SAVED {name} ({tgt.stat().st_size // 1024} KB)")


async def unlock(page, join_code: str):
    await page.wait_for_timeout(800)
    boxes = page.locator("#codeBoxes input")
    if join_code and await boxes.count() == 4 and await boxes.first.is_visible():
        for i, ch in enumerate(str(join_code)[:4]):
            await boxes.nth(i).fill(ch)
        await page.wait_for_timeout(1500)


async def wait_kavya_live(page, timeout_ms: int = 18000):
    """Wait until Voqalize reports Live AND the WebGL 2 canvas is actually mounted."""
    t0 = time.monotonic()
    try:
        await page.wait_for_function(
            """() => {
              const st = document.getElementById('vqStatus');
              const cv = document.querySelector('#vqAvatarMount canvas');
              const liveText = st && /live/i.test(st.textContent || '');
              return liveText && !!cv && cv.width > 0 && cv.height > 0;
            }""",
            timeout=timeout_ms,
        )
        print(f"  Kavya LIVE + WebGL 2 canvas ready in {time.monotonic() - t0:.2f}s")
    except Exception:
        # Log actual status so we know what happened
        st_txt = await page.evaluate(
            """() => ({
              status: document.getElementById('vqStatus')?.textContent,
              mood: document.getElementById('vqMood')?.textContent,
              canvas: !!document.querySelector('#vqAvatarMount canvas'),
            })"""
        )
        print(f"  Kavya wait timed out after {time.monotonic() - t0:.2f}s: {st_txt}")
    await page.wait_for_timeout(1500)


async def main():
    join_code, ocookie, ktok = get_demo_state()
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=d3d11",
                "--ignore-gpu-blocklist",
                "--use-fake-ui-for-media-stream",
                "--use-fake-device-for-media-stream",
                "--autoplay-policy=no-user-gesture-required",
            ],
        )

        # ---- 1. v4_07_vq_popout.webm (audio 14.74s -> record ONLY after Live + canvas ready!)
        # We start a fresh context, unlock Table 1, click #vqFab, wait for LIVE,
        # record the clean pop-out clip starting right BEFORE the pop-out so the
        # trimmed final clip has zero "Connecting..." frames!
        print("\n[1/4] Recording v4_07_vq_popout.webm ...")
        ctx = await browser.new_context(viewport=VP, record_video_dir=str(OUT), record_video_size=VP, permissions=["microphone"])
        page = await ctx.new_page()
        await page.goto(f"{BASE}/t/{TABLE_TOKEN}", wait_until="domcontentloaded")
        await unlock(page, join_code)
        gstate = await ctx.storage_state()
        await page.locator("#vqFab").click()
        await wait_kavya_live(page, timeout_ms=20000)
        # Note the elapsed time before popping out so we can trim cleanly via ffmpeg if needed
        mark_t = await page.evaluate("() => performance.now() / 1000")
        await page.evaluate(POPOUT_JS, True)
        await page.wait_for_timeout(1200)
        await page.screenshot(path=str(OUT / "final_check_popout.png"))
        await page.wait_for_timeout(6800)
        await page.evaluate(POPOUT_JS, False)
        await page.wait_for_timeout(6500)
        await save(ctx, page, "v4_07_vq_popout_raw.webm")
        print(f"  v4_07 mark_t (pop-out start in raw clip) ~ {mark_t:.2f}s")

        # Save metadata marker so build step knows exact clean start offset
        (OUT / "v4_07_offset.txt").write_text(f"{max(0.0, mark_t - 0.8):.2f}", encoding="utf-8")

        # ---- 2. v4_11_kitchen.webm (audio 14.54s -> record ~17.5s, FULL bold Kitchen TV ticket!)
        print("\n[2/4] Recording v4_11_kitchen.webm ...")
        ctx = await browser.new_context(viewport=VP, record_video_dir=str(OUT), record_video_size=VP)
        page = await ctx.new_page()
        await page.goto(f"{BASE}/kitchen/{ktok}", wait_until="domcontentloaded")
        await page.wait_for_timeout(900)
        sb = page.locator("button:has-text('Start display')").first
        if await sb.count() > 0 and await sb.is_visible():
            await sb.click()
        await page.wait_for_timeout(1800)
        # Make Kitchen TV fill the 1920x1080 screen boldly and crisply when 1 ticket is active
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
        # Populate the live spoken Kannada banner explicitly so it mirrors the audio cue
        await page.evaluate("""() => {
          const say = document.getElementById('say');
          if (say) {
            say.classList.remove('hidden');
            say.textContent = '🔊 ಟೇಬಲ್ 1: 1 ಮಸಾಲಾ ದೋಸೆ, 1 ಫಿಲ್ಟರ್ ಕಾಫಿ';
          }
        }""")
        await page.wait_for_timeout(4500)
        await page.screenshot(path=str(OUT / "final_check_kitchen.png"))
        await page.wait_for_timeout(11500)
        await save(ctx, page, "v4_11_kitchen.webm")

        # ---- 3. v4_12_games.webm (audio 10.82s -> record ~14s, VISIBLE #sMain button.open-games!)
        print("\n[3/4] Recording v4_12_games.webm ...")
        ctx = await browser.new_context(viewport=VP, storage_state=gstate, record_video_dir=str(OUT), record_video_size=VP)
        page = await ctx.new_page()
        await page.goto(f"{BASE}/t/{TABLE_TOKEN}", wait_until="domcontentloaded")
        await unlock(page, join_code)
        await page.wait_for_timeout(1200)
        # Click the VISIBLE games icon button inside #sMain (NOT the hidden welcome button!)
        gb = page.locator("#sMain button.open-games").first
        await gb.wait_for(state="visible", timeout=8000)
        await gb.click()
        await page.wait_for_timeout(5200)
        await page.screenshot(path=str(OUT / "final_check_games.png"))
        # Scroll games hub slightly to reveal every game card (Dosa Flip, Chai Catch, Spice Match, Lucky Spin, Housie, Quiz, Bill Roulette)
        await page.evaluate("""() => {
          const el = document.querySelector('.gx-body');
          if (el) el.scrollTo({top: 320, behavior: 'smooth'});
        }""")
        await page.wait_for_timeout(2400)
        # Launch Dosa Flip live so viewers see real animated gameplay!
        df = page.locator(".gx-card[data-g='dosa']").first
        if await df.count() > 0 and await df.is_visible():
            await df.click()
            await page.wait_for_timeout(5200)
            await page.screenshot(path=str(OUT / "final_check_dosa_flip.png"))
        else:
            await page.wait_for_timeout(4500)
        await page.wait_for_timeout(1200)
        await save(ctx, page, "v4_12_games.webm")

        # ---- 4. v4_13_owner_vq.webm (audio 25.03s -> record ~28.5s, scroll Owner details + Live Kavya + confirm_token!)
        print("\n[4/4] Recording v4_13_owner_vq.webm ...")
        ctx = await browser.new_context(viewport=VP, record_video_dir=str(OUT), record_video_size=VP, permissions=["microphone"])
        await ctx.add_cookies([{"name": "bd_owner", "value": ocookie, "domain": "localhost", "path": "/"}])
        page = await ctx.new_page()
        await page.goto(f"{BASE}/dashboard", wait_until="domcontentloaded")
        await page.wait_for_timeout(3200)
        # Smooth scroll down showing all owner live details (revenue, busy tables, Table 1 ₹110, Kannada alerts)
        await page.evaluate("() => window.scrollTo({top: 420, behavior: 'smooth'})")
        await page.wait_for_timeout(3600)
        await page.evaluate("() => window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
        await page.wait_for_timeout(2800)
        await page.evaluate("() => window.scrollTo({top: 0, behavior: 'smooth'})")
        await page.wait_for_timeout(1800)
        # Open Voqalize Kavya in the corner & wait until LIVE + canvas mounted
        await page.locator("#vqFab").click()
        await wait_kavya_live(page, timeout_ms=16000)
        await page.evaluate(POPOUT_JS, True)
        await page.wait_for_timeout(3600)
        await page.evaluate(POPOUT_JS, False)
        await page.wait_for_timeout(1000)
        # Stage the 90s confirm_token gate for "Free Table 1"
        await page.evaluate(
            "() => window.BoloVoqalize.dispatch({command:'show_confirm_op',payload:{op:'free_table',confirm_token:'demo_tok',label:'Free Table 1 (90s confirm_token gate)'}})"
        )
        await page.wait_for_timeout(1600)
        await page.screenshot(path=str(OUT / "final_check_owner.png"))
        await page.wait_for_timeout(6000)
        await save(ctx, page, "v4_13_owner_vq.webm")

        await browser.close()
    print("\nALL 4 FINAL CLIPS RECORDED!")


if __name__ == "__main__":
    asyncio.run(main())
