#!/usr/bin/env python3
"""demo.py - make a narrated demo video of a website (part of Noxa's Dev Team).

  make <script.json> --out <folder> [--engine auto|elevenlabs|openai|system] [--voice NAME] [--keep]
  voices                  show which voice engines work on this machine
  setup                   install or check the tool's own dependencies
  clean <run-folder>      delete one run this tool made

A script is a list of steps; each step has words to say and browser actions to show. The tool
makes the voice first, then records the browser doing each step while that step's voice plays,
then joins voice, video and captions into one MP4.

Voices: ELEVENLABS_API_KEY or OPENAI_API_KEY in the environment gives a human-sounding voice;
without a key the computer's own voice is used (macOS `say`, Windows SAPI, Linux espeak-ng).
The tool installs itself into ~/.cache/noxadevteam/demo-video (override: NOXA_DEMO_HOME).
Chromium is shared with video-capture through Playwright's browser cache.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

PINS = ["playwright==1.60.0", "imageio-ffmpeg==0.6.0"]      # same versions as video-capture
TOOL_HOME = Path(os.environ.get("NOXA_DEMO_HOME", str(Path.home() / ".cache" / "noxadevteam" / "demo-video")))
VENV = TOOL_HOME / "venv"
READY = TOOL_HOME / ".ready-v1"
IS_WIN, IS_MAC = os.name == "nt", sys.platform == "darwin"
MARKER = ".noxa-demo-run"
MARKER_TEXT = "created by demo-video; safe to delete with `demo.py clean`\n"
EXIT_USAGE, EXIT_STEP, EXIT_UNREACHABLE, EXIT_INSTALL, EXIT_VOICE = 2, 3, 4, 6, 7
GAP_S = 0.45                   # pause after each step's voice before the next step starts
ELEVEN_DEFAULT = "JBFqnCBsd6RMkjVDRZzb"            # a premade ElevenLabs voice; override with --voice
OPENAI_DEFAULT = "alloy"
MAC_PREFERRED = ["Ava (Premium)", "Zoe (Premium)", "Evan (Premium)", "Ava (Enhanced)",
                 "Samantha (Enhanced)", "Samantha", "Daniel"]
ACTIONS = ("goto", "click", "fill", "press", "hover", "scroll", "wait", "select")

CURSOR_JS = r"""
(() => {
  if (window.__noxaCursor) return; window.__noxaCursor = true;
  const store = (v) => { try { if (v) sessionStorage.setItem('__noxa_pos', v); return sessionStorage.getItem('__noxa_pos'); } catch (e) { return null; } };
  const make = () => {
    if (!document.body) { requestAnimationFrame(make); return; }
    const c = document.createElement('div'); c.id = '__noxa_cursor';
    c.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l16 10-7 1.5L9.5 21z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, {position: 'fixed', left: '0', top: '0', zIndex: '2147483647', pointerEvents: 'none',
      transition: 'transform .5s cubic-bezier(.22,1,.36,1)', willChange: 'transform'});
    const p = JSON.parse(store() || JSON.stringify([innerWidth / 2, innerHeight / 2]));
    c.style.transform = `translate(${p[0] - 4}px, ${p[1] - 2}px)`; document.body.appendChild(c);
  };
  make();
  window.__noxaMove = (x, y) => { const c = document.getElementById('__noxa_cursor'); store(JSON.stringify([x, y]));
    if (c) c.style.transform = `translate(${x - 4}px, ${y - 2}px)`; };
  window.__noxaClick = (x, y) => { const r = document.createElement('div');
    Object.assign(r.style, {position: 'fixed', left: (x - 18) + 'px', top: (y - 18) + 'px', width: '36px', height: '36px',
      borderRadius: '50%', border: '3px solid rgba(37,99,235,.85)', zIndex: '2147483646', pointerEvents: 'none',
      transition: 'transform .45s ease-out, opacity .45s ease-out', transform: 'scale(.4)', opacity: '1'});
    document.body.appendChild(r); requestAnimationFrame(() => { r.style.transform = 'scale(1.5)'; r.style.opacity = '0'; });
    setTimeout(() => r.remove(), 600); };
})();
"""


def log(msg):
    print("[demo-video] " + msg, file=sys.stderr, flush=True)


def die(msg, code=EXIT_USAGE):
    log("error: " + msg)
    sys.exit(code)


# ---------------------------------------------------------------- bootstrap

def venv_python():
    return VENV / ("Scripts/python.exe" if IS_WIN else "bin/python")


def running_in_tool_venv():
    try:
        return Path(sys.prefix).resolve() == VENV.resolve()
    except OSError:
        return False


def bootstrap():
    """Re-exec inside the tool's own venv, creating it on first use."""
    if running_in_tool_venv():
        return
    healthy = venv_python().exists() and subprocess.call(
        [str(venv_python()), "-c", "import playwright, imageio_ffmpeg"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    if not (READY.exists() and healthy):
        if VENV.exists() and not healthy:
            shutil.rmtree(str(VENV), ignore_errors=True)     # a half-built venv never repairs itself
        log("first run: installing the tool into %s (about 1 minute)" % TOOL_HOME)
        TOOL_HOME.mkdir(parents=True, exist_ok=True)
        try:
            if not venv_python().exists():
                subprocess.check_call([sys.executable, "-m", "venv", str(VENV)])
            py = str(venv_python())
            subprocess.check_call([py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--upgrade", "pip"])
            subprocess.check_call([py, "-m", "pip", "install", "-q", "--disable-pip-version-check"] + PINS)
            subprocess.check_call([py, "-m", "playwright", "install", "chromium", "--only-shell"])
        except (subprocess.CalledProcessError, OSError) as e:
            die("install failed (%s). Fix the cause above, then run `setup` again. If it keeps failing, "
                "delete %s and retry." % (e, TOOL_HOME), EXIT_INSTALL)
        READY.write_text("ok\n")
        log("install complete")
    cmd = [str(venv_python()), os.path.abspath(__file__)] + sys.argv[1:]
    if IS_WIN:                              # execv on Windows does not hand over the console cleanly
        sys.exit(subprocess.call(cmd))
    os.execv(cmd[0], cmd)


def ffmpeg_exe():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run_ffmpeg(args):
    p = subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y"] + args,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        die("ffmpeg failed: %s" % p.stderr.strip()[-600:])


# ---------------------------------------------------------------- run folders

def new_run_dir(out, name):
    base = Path(out).expanduser()
    base.mkdir(parents=True, exist_ok=True)
    stem = "%s-%s" % (re.sub(r"[^a-zA-Z0-9]+", "-", name).strip("-")[:40] or "demo", time.strftime("%Y%m%d-%H%M%S"))
    for i in range(100):                    # two runs in the same second must not collide
        run = base / (stem if i == 0 else "%s-%d" % (stem, i + 1))
        try:
            run.mkdir(mode=0o700)
            break
        except FileExistsError:
            continue
    else:
        die("could not create a run folder in %s" % base)
    (run / MARKER).write_text(MARKER_TEXT)
    (run / ".gitignore").write_text("*\n")  # never committed, in any repo
    (run / "manifest.json").write_text(json.dumps({"tool": "demo-video", "status": "incomplete"}))
    log("run_dir: %s" % run)
    return run


def is_run_dir(path):
    try:
        return (path / MARKER).read_text() == MARKER_TEXT and (path / "manifest.json").is_file()
    except OSError:
        return False


# ---------------------------------------------------------------- script

def load_script(path):
    try:
        s = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        die("cannot read the script %s: %s" % (path, e))
    if not isinstance(s, dict) or not s.get("url") or not isinstance(s.get("steps"), list) or not s["steps"]:
        die('the script needs "url" and a non-empty "steps" list')
    if len(s["steps"]) > 60:
        die("at most 60 steps per video; split it into two videos")
    for i, st in enumerate(s["steps"], 1):
        if not isinstance(st, dict) or not str(st.get("say", "")).strip():
            die('step %d needs "say": the words for that step' % i)
        for act in st.get("do", []):
            if not isinstance(act, dict) or not any(k in act for k in ACTIONS):
                die("step %d has an action with none of %s: %r" % (i, ", ".join(ACTIONS), act))
    return s


def srt_time(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


# ---------------------------------------------------------------- voice

def http_audio(url, payload, headers, out):
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            out.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        die("the voice service answered %s: %s" % (e.code, body), EXIT_VOICE)
    except urllib.error.URLError as e:
        die("could not reach the voice service: %s" % e.reason, EXIT_VOICE)


def mac_voices():
    out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
    return [m.group(1).strip() for m in re.finditer(r"^(.+?)\s{2,}(en_[A-Z]{2})\s", out, re.M)]


def pick_engine(requested):
    if requested != "auto":
        return requested
    if os.environ.get("ELEVENLABS_API_KEY"):
        return "elevenlabs"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    return "system"


def system_voice(requested):
    if not IS_MAC:
        return requested
    have = mac_voices()
    if requested:
        if requested not in have:
            die('macOS has no voice "%s". Run `voices` to see the ones installed.' % requested, EXIT_VOICE)
        return requested
    return next((v for v in MAC_PREFERRED if v in have), have[0] if have else None)


def speak(engine, voice, text, work, idx):
    """Make one clip and return a 44.1 kHz mono WAV path."""
    raw = work / ("clip%02d.raw" % idx)
    if engine == "elevenlabs":
        key = os.environ.get("ELEVENLABS_API_KEY") or die("ELEVENLABS_API_KEY is not set", EXIT_VOICE)
        http_audio("https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_128" % (voice or ELEVEN_DEFAULT),
                   {"text": text, "model_id": "eleven_multilingual_v2"},
                   {"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"}, raw)
    elif engine == "openai":
        key = os.environ.get("OPENAI_API_KEY") or die("OPENAI_API_KEY is not set", EXIT_VOICE)
        http_audio("https://api.openai.com/v1/audio/speech",
                   {"model": "gpt-4o-mini-tts", "voice": voice or OPENAI_DEFAULT, "input": text, "response_format": "wav",
                    "instructions": "A friendly, calm product-demo presenter. Clear, steady pace."},
                   {"Authorization": "Bearer " + key, "Content-Type": "application/json"}, raw)
    else:
        txt = work / ("clip%02d.txt" % idx)
        txt.write_text(text, encoding="utf-8")
        if IS_MAC:
            cmd = ["say", "-o", str(raw.with_suffix(".aiff")), "-f", str(txt)] + (["-v", voice] if voice else [])
            raw = raw.with_suffix(".aiff")
        elif IS_WIN:
            ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                  "$s.SetOutputToWaveFile('%s'); $s.Speak([IO.File]::ReadAllText('%s')); $s.Dispose()"
                  % (str(raw).replace("'", "''"), str(txt).replace("'", "''")))
            cmd = ["powershell", "-NoProfile", "-Command", ps]
        else:
            exe = shutil.which("espeak-ng") or shutil.which("espeak") or die(
                "no voice found: install espeak-ng, or set OPENAI_API_KEY or ELEVENLABS_API_KEY", EXIT_VOICE)
            cmd = [exe, "-w", str(raw), "-f", str(txt)]
        if subprocess.run(cmd, capture_output=True).returncode != 0 or not raw.exists():
            die("the computer's voice failed for step %d" % (idx + 1), EXIT_VOICE)
    wav = work / ("clip%02d.wav" % idx)
    run_ffmpeg(["-i", str(raw), "-ar", "44100", "-ac", "1", str(wav)])
    with wave.open(str(wav)) as w:
        return wav, w.getnframes() / float(w.getframerate())


# ---------------------------------------------------------------- browser

def point_at(page, loc):
    loc.scroll_into_view_if_needed(timeout=10000)
    box = loc.bounding_box()
    if not box:
        return None
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.evaluate("([x, y]) => window.__noxaMove && window.__noxaMove(x, y)", [x, y])
    page.wait_for_timeout(560)              # let the drawn cursor glide there before acting
    page.mouse.move(x, y)
    return x, y


def do_action(page, act, base):
    if "goto" in act:
        page.goto(urllib.parse.urljoin(base, str(act["goto"])), wait_until="load", timeout=30000)
        page.wait_for_timeout(600)
    elif "wait" in act:
        page.wait_for_timeout(int(act["wait"]))
    elif "press" in act:
        page.keyboard.press(str(act["press"]))
        page.wait_for_timeout(300)
    elif "scroll" in act:
        to = act["scroll"]
        js = {"bottom": "window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'smooth'})",
              "top": "window.scrollTo({top: 0, behavior: 'smooth'})"}.get(to)
        page.evaluate(js) if js else page.evaluate("y => window.scrollBy({top: y, behavior: 'smooth'})", int(to))
        page.wait_for_timeout(1100)
    else:
        sel = act.get("click") or act.get("fill") or act.get("hover") or act.get("select")
        loc = page.locator(str(sel)).first
        pos = point_at(page, loc)
        if "hover" in act:
            loc.hover(timeout=10000)
        elif "select" in act:
            loc.select_option(str(act.get("value", "")), timeout=10000)
        else:
            if pos:
                page.evaluate("([x, y]) => window.__noxaClick && window.__noxaClick(x, y)", list(pos))
            loc.click(timeout=10000)
            if "fill" in act:
                loc.fill("", timeout=10000)
                loc.press_sequentially(str(act.get("text", "")), delay=55)
        page.wait_for_timeout(350)


def record(script, clips, work, width, height):
    from playwright.sync_api import sync_playwright, Error as PwError
    base = script["url"]
    timeline = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1,
                                  record_video_dir=str(work), record_video_size={"width": width, "height": height})
        ctx.add_init_script(CURSOR_JS)
        page = ctx.new_page()
        t_open = time.monotonic()           # the video starts when the page opens
        try:
            page.goto(base, wait_until="load", timeout=30000)
        except PwError as e:
            die("could not open %s (%s). Is the site running?" % (base, str(e).splitlines()[0]), EXIT_UNREACHABLE)
        page.wait_for_timeout(900)
        t0 = time.monotonic() - t_open      # trim everything before the site has painted
        for i, step in enumerate(script["steps"]):
            start = time.monotonic() - t_open
            for act in step.get("do", []):
                try:
                    do_action(page, act, base)
                except PwError as e:
                    die("step %d, action %s failed: %s" % (i + 1, json.dumps(act), str(e).splitlines()[0]), EXIT_STEP)
            left = clips[i][1] + GAP_S - (time.monotonic() - t_open - start)
            if left > 0:
                page.wait_for_timeout(int(left * 1000))
            timeline.append({"step": i + 1, "start": round(start - t0, 3), "voice_s": round(clips[i][1], 3),
                             "say": step["say"]})
        page.wait_for_timeout(1200)
        video = page.video.path()
        ctx.close()                          # the video file is only complete after the context closes
        browser.close()
    return Path(video), t0, timeline


# ---------------------------------------------------------------- commands

def cmd_make(a):
    script = load_script(a.script)
    width, height = int(script.get("width", a.width)), int(script.get("height", a.height))
    engine = pick_engine(a.engine)
    voice = a.voice or script.get("voice")
    if engine == "system":
        voice = system_voice(voice)
    run = new_run_dir(a.out, script.get("title") or "demo")
    work = run / "work"
    work.mkdir()
    log("voice: %s%s" % (engine, " (%s)" % voice if voice else ""))
    clips = [speak(engine, voice, st["say"].strip(), work, i) for i, st in enumerate(script["steps"])]
    log("voice ready: %d clips, %.1f s of speech" % (len(clips), sum(c[1] for c in clips)))
    video, t0, timeline = record(script, clips, work, width, height)
    srt = run / "demo.srt"
    srt.write_text("".join("%d\n%s --> %s\n%s\n\n" % (s["step"], srt_time(s["start"]),
                                                       srt_time(s["start"] + s["voice_s"]), s["say"])
                           for s in timeline), encoding="utf-8")
    inputs, chains = ["-ss", "%.3f" % t0, "-i", str(video)], []
    for i, (wav, _dur) in enumerate(clips):
        inputs += ["-i", str(wav)]
        ms = max(0, int(timeline[i]["start"] * 1000))
        chains.append("[%d:a]adelay=delays=%d:all=1[a%d]" % (i + 1, ms, i))
    mix = "".join("[a%d]" % i for i in range(len(clips)))
    graph = ";".join(chains) + ";%samix=inputs=%d:normalize=0:dropout_transition=0[aout]" % (mix, len(clips))
    out = run / "demo.mp4"
    run_ffmpeg(inputs + ["-i", str(srt), "-filter_complex", graph, "-map", "0:v", "-map", "[aout]",
                         "-map", "%d:s" % (len(clips) + 1), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                         "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
                         "-movflags", "+faststart", str(out)])
    shutil.copyfile(a.script, run / "script.json")
    if not a.keep:
        shutil.rmtree(str(work), ignore_errors=True)
    total = timeline[-1]["start"] + timeline[-1]["voice_s"] + 1.2 if timeline else 0
    m = {"tool": "demo-video", "status": "complete", "video": str(out), "captions": str(srt),
         "engine": engine, "voice": voice, "size": [width, height], "length_s": round(total, 1),
         "mb": round(out.stat().st_size / 1e6, 1), "steps": timeline}
    (run / "manifest.json").write_text(json.dumps(m, indent=2))
    print(json.dumps({k: m[k] for k in ("video", "captions", "engine", "voice", "length_s", "mb")}, indent=2))


def cmd_voices(_a):
    rows = {"elevenlabs": "ready" if os.environ.get("ELEVENLABS_API_KEY") else "no ELEVENLABS_API_KEY",
            "openai": "ready" if os.environ.get("OPENAI_API_KEY") else "no OPENAI_API_KEY"}
    if IS_MAC:
        have = mac_voices()
        rows["system"] = "ready, default voice: %s" % system_voice(None)
        rows["system_voices"] = have
    elif IS_WIN:
        rows["system"] = "ready (Windows built-in voice)"
    else:
        rows["system"] = "ready" if (shutil.which("espeak-ng") or shutil.which("espeak")) else "install espeak-ng"
    rows["auto_picks"] = pick_engine("auto")
    print(json.dumps(rows, indent=2))


def cmd_setup(_a):
    subprocess.call([sys.executable, "-m", "playwright", "install", "chromium", "--only-shell"])
    print(json.dumps({"tool_home": str(TOOL_HOME), "ffmpeg": ffmpeg_exe(), "python": sys.executable}, indent=2))


def cmd_clean(a):
    run = Path(a.run).expanduser()
    if run.is_symlink() or not is_run_dir(run):
        die("%s is not a demo-video run folder; nothing deleted" % run)
    shutil.rmtree(str(run))
    log("deleted %s" % run)


def main():
    ap = argparse.ArgumentParser(description="Make a narrated demo video of a website.")
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("make", help="voice + record + join into demo.mp4")
    m.add_argument("script", help="script JSON: url, steps[{say, do[]}]")
    m.add_argument("--out", required=True, help="parent folder; a run folder is made inside it")
    m.add_argument("--engine", default="auto", choices=["auto", "elevenlabs", "openai", "system"])
    m.add_argument("--voice", help="voice name or id for the chosen engine")
    m.add_argument("--width", type=int, default=1440)
    m.add_argument("--height", type=int, default=900)
    m.add_argument("--keep", action="store_true", help="keep the raw recording and voice clips")
    sp.add_parser("voices", help="show the voice engines that work here")
    sp.add_parser("setup", help="install or check dependencies")
    c = sp.add_parser("clean", help="delete one run folder this tool made")
    c.add_argument("run")
    a = ap.parse_args()
    if a.cmd not in ("voices", "clean"):
        bootstrap()
    {"make": cmd_make, "voices": cmd_voices, "setup": cmd_setup, "clean": cmd_clean}[a.cmd](a)


if __name__ == "__main__":
    main()
