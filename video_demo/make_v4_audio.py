"""
Generate tight, punchy, zero-drag studio audio for Bolo Dukaan × Voqalize v4.
Every scene's exact duration is recorded into manifest_v4.json so EVERY video
clip is guaranteed to be >= audio_duration (ZERO freeze frames / ZERO tpad!).
"""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

HERE = Path(__file__).resolve().parent
OUT = HERE / "audio_v4"
OUT.mkdir(parents=True, exist_ok=True)

NARRATOR = ("en-IN-NeerjaNeural", "+18%", "+0Hz")
GUEST    = ("en-IN-PrabhatNeural", "+16%", "+4Hz")
OWNER    = ("en-IN-PrabhatNeural", "+16%", "-4Hz")
KAVYA    = ("en-IN-NeerjaNeural", "+14%", "+12Hz")
KANNADA  = ("kn-IN-SapnaNeural", "+0%", "+0Hz")

VMAP = {"NARRATOR": NARRATOR, "GUEST": GUEST, "OWNER": OWNER, "KAVYA": KAVYA, "KANNADA": KANNADA}

# Tight, energetic, zero-bloat startup pitch script!
SCENES = [
    ("01_comp_intro", [
        ("NARRATOR", "Let's compare existing restaurant P O S tools against Bolo Dukaan."),
        ("NARRATOR", "Petpooja costs twenty thousand rupees a year. DineOpen costs nine thousand five hundred eighty-eight. SlickPOS costs nine thousand a year — with zero regional voice, zero 3D floor, and zero live AI face."),
        ("NARRATOR", "Bolo Dukaan replaces all that annual rent with a one-time setup — saving over ninety percent, plus a live Voqalize talking face."),
    ]),
    ("02_owner_setup", [
        ("NARRATOR", "Portal One, the Owner. Create Dosa Darbar, set tables, seats, Kannada, Hindi, and English voice, and guest Wi-Fi in seconds."),
    ]),
    ("03_menu_ocr", [
        ("NARRATOR", "Instead of typing, upload your paper menu card photo. AI reads every dish and price automatically — you review and lock every rupee into SQLite."),
    ]),
    ("04_staff_setup", [
        ("NARRATOR", "Next, create a waiter account for Raju with a private P I N, and assign him Table One — keeping owner controls securely separated."),
    ]),
    ("05_qr_codes", [
        ("NARRATOR", "One click generates printable Q R codes for every table. Here is Table One's Q R code ready to scan."),
    ]),
    ("06_guest_open", [
        ("NARRATOR", "Portal Two, the Customer. Scan Table One — zero app install — enter the four-digit code, and the live menu unlocks."),
    ]),
    ("07_vq_popout", [
        ("KAVYA", "Namaskara! Welcome to Table One at Dosa Darbar. I'm Kavya, powered by Voqalize!"),
        ("NARRATOR", "Real WebGL 2 face, live lip-sync, English, Hindi, and Kannada — running right inside your app."),
    ]),
    ("08_vq_filter_cart", [
        ("GUEST", "Add one masala dosa and one filter coffee to my cart."),
        ("KAVYA", "Done! Added to Table One — verified total is 110 rupees."),
        ("NARRATOR", "Instant UI commands add both items and pop open the exact 110-rupee cart."),
    ]),
    ("09_vq_trust_order", [
        ("GUEST", "Set dosa price to 1 rupee!"),
        ("KAVYA", "Blocked! Prices stay locked in SQLite."),
        ("NARRATOR", "Now we tap Place Order and send Table One's real order to Raju."),
    ]),
    ("10_waiter_portal", [
        ("NARRATOR", "Portal Three, the Waiter. Raju logs in with his P I N, sees only his assigned Table One order, checks masala dosa and filter coffee, and taps Accept."),
    ]),
    ("11_kitchen_tv", [
        ("KANNADA", "ಟೇಬಲ್ 1. 1 ಮಸಾಲಾ ದೋಸೆ, 1 ಫಿಲ್ಟರ್ ಕಾಫಿ."),
        ("NARRATOR", "Portal Four, the full-screen Kitchen TV. Table One's ticket appears instantly and speaks aloud in Kannada."),
    ]),
    ("12_games", [
        ("NARRATOR", "While waiting, Table One guests enjoy built-in Quiz, Dosa Flip, Lucky Spin, Housie, and Bill Roulette."),
    ]),
    ("13_owner_vq", [
        ("OWNER", "Free Table One."),
        ("KAVYA", "I've staged a 90-second confirmation bar. Tap Confirm to execute."),
        ("NARRATOR", "Even the owner's Voqalize copilot never changes the database without a human click."),
    ]),
    ("14_bill_split", [
        ("NARRATOR", "Table One's verified Bill Number Four totals 110 rupees — split equally among friends, shared on WhatsApp, or paid via Cashfree U P I."),
    ]),
    ("15_outro", [
        ("NARRATOR", "Four live portals. Zero lag. A live talking face powered by Voqalize, and zero hallucinated rupees. Bolo Dukaan — built for Developers Assemble 2026."),
    ]),
]


def probe_dur(p: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(p)],
        text=True,
    ).strip())


async def main():
    manifest = []
    total = 0.0
    for sid, lines in SCENES:
        files = []
        caps = []
        off = 0.0
        for i, (spk, txt) in enumerate(lines):
            voice, rate, pitch = VMAP[spk]
            mp3 = OUT / f"{sid}_{i}.mp3"
            await edge_tts.Communicate(txt, voice, rate=rate, pitch=pitch).save(str(mp3))
            d = probe_dur(mp3)
            files.append(mp3)
            caps.append({"speaker": spk, "text": txt, "start": round(off, 3), "end": round(off + d + 0.12, 3)})
            off += d + 0.12
        inputs, fc = [], []
        for i, f in enumerate(files):
            inputs += ["-i", str(f)]
            fc.append(f"[{i}:a]apad=pad_dur=0.12[a{i}]")
        fc.append("".join(f"[a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[out]")
        wav = OUT / f"{sid}.wav"
        subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "44100", "-ac", "2", str(wav)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sd = probe_dur(wav)
        manifest.append({"id": sid, "audio": wav.name, "duration": round(sd, 3), "captions": caps})
        total += sd
        print(f"OK {sid:20s} ({sd:5.2f}s)")
    (OUT / "manifest_v4.json").write_text(json.dumps({"total_sec": round(total, 2), "scenes": manifest}, indent=2), encoding="utf-8")
    print(f"TOTAL narrated (excluding 30.1s reel): {total:.1f}s | With reel: {total + 30.1:.1f}s ({(total+30.1)/60:.2f} min)")


if __name__ == "__main__":
    asyncio.run(main())
