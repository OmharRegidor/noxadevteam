#!/usr/bin/env python3
"""video-capture: record a website (or take any video) and turn it into frames an AI can read.

An AI model cannot watch a video. It can read images and numbers. This tool records real
motion in real time, uses FFmpeg to cut it into contact sheets, key frames and detail strips,
and asks the browser for the timing it declared for every CSS animation and transition.

Subcommands
  setup                  install or check the tool's own dependencies
  record <url>           drive Chromium, record video, log animation timings, extract frames
  frames <video>         extract frames from any existing video (a phone or QuickTime recording)
  screen                 record the screen with FFmpeg; the USER must allow it (NOXA_ALLOW_SCREEN=1)
  compare <runA> <runB>  put two runs side by side, e.g. a reference site and our build
  clean <run-dir>        delete a run directory this tool created

Every run lives in one folder inside --out. `clean` removes it.
The tool installs itself into ~/.cache/noxadevteam/video-capture (override: NOXA_VIDEO_HOME).
Chromium goes into Playwright's shared browser cache.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

PINS = ["playwright==1.60.0", "imageio-ffmpeg==0.6.0"]      # the versions this tool was tested with
TOOL_HOME = Path(os.environ.get("NOXA_VIDEO_HOME", str(Path.home() / ".cache" / "noxadevteam" / "video-capture")))
VENV = TOOL_HOME / "venv"
READY = TOOL_HOME / ".ready-v2"
IS_WIN = os.name == "nt"
MARKER = ".noxa-video-run"
MARKER_TEXT = "created by video-capture; safe to delete with `capture.py clean`\n"
SHEET_COLS, SHEET_ROWS = 4, 3                               # 12 tiles per contact sheet
EXIT_LOAD_FAILED, EXIT_BLOCKED, EXIT_PAGE_ERROR = 4, 5, 8
TXT = {"text": True, "encoding": "utf-8", "errors": "replace"}
# Our own dev server: cookie banners are left alone and bot-check rules do not apply.
LOCAL_RE = re.compile(r"^https?://(localhost|[a-z0-9.-]+\.localhost|127(\.\d{1,3}){3}|0\.0\.0\.0|\[::1\])(:|/|$)", re.I)
# net errors that mean "nothing is listening", as opposed to a route that answered badly
UNREACHABLE = ("ERR_CONNECTION_REFUSED", "ERR_NAME_NOT_RESOLVED", "ERR_ADDRESS_UNREACHABLE",
               "ERR_CONNECTION_TIMED_OUT", "ERR_INTERNET_DISCONNECTED", "NS_ERROR_CONNECTION_REFUSED",
               "NS_ERROR_UNKNOWN_HOST", "NS_ERROR_NET_TIMEOUT")


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def die(msg, code=2):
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
    healthy = venv_python().exists() and subprocess.call([str(venv_python()), "-c", "import playwright, imageio_ffmpeg"],
                                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    if not (READY.exists() and healthy):
        if VENV.exists() and not healthy:
            shutil.rmtree(str(VENV), ignore_errors=True)     # a half-built venv never repairs itself
        log("first run: installing the tool into %s" % TOOL_HOME)
        log("  about 190 MB here, plus about 190 MB of headless Chromium in Playwright's browser cache")
        try:
            TOOL_HOME.mkdir(parents=True, exist_ok=True)
            if not venv_python().exists():
                subprocess.check_call([sys.executable, "-m", "venv", str(VENV)])
            py = str(venv_python())
            subprocess.check_call([py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--upgrade", "pip"])
            subprocess.check_call([py, "-m", "pip", "install", "-q", "--disable-pip-version-check"] + PINS)
            subprocess.check_call([py, "-m", "playwright", "install", "chromium", "--only-shell"])
        except (subprocess.CalledProcessError, OSError) as e:
            shutil.rmtree(str(VENV), ignore_errors=True)     # so the next attempt starts clean
            die("install failed (%s). Fix the cause shown above, then run `setup` again. If it keeps failing, "
                "delete %s and retry. On Linux you may also need: sudo %s -m playwright install-deps chromium"
                % (e, TOOL_HOME, venv_python()), 6)
        READY.write_text(" ".join(PINS) + "\n")
        log("install complete")
    cmd = [str(venv_python()), os.path.abspath(__file__)] + sys.argv[1:]
    if IS_WIN:                              # execv on Windows does not hand over the console cleanly
        sys.exit(subprocess.call(cmd))
    os.execv(cmd[0], cmd)


def ensure_headed_browser():
    """Full Chromium is only needed for --headed, so fetch it the first time someone asks."""
    log("making sure full Chromium is installed for --headed (one time, about 340 MB)")
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])


def ffmpeg_exe():
    found = shutil.which("ffmpeg")
    if found:
        return found
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run_ffmpeg(args, check=True):
    cmd = [ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y"] + args
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT)
    if check and proc.returncode != 0:
        die("ffmpeg failed: %s\n%s" % (" ".join(cmd[1:8]), proc.stderr.strip()[-800:]), 3)
    return proc


def probe_video(video):
    """Duration and frame rate. Playwright's webm has no duration header, so decode it to be sure."""
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(video), "-f", "null", "-"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT)
    times = re.findall(r"time=(\d+):(\d+):([\d.]+)", proc.stderr)
    duration = 0.0
    if times:
        h, m, s = times[-1]
        duration = int(h) * 3600 + int(m) * 60 + float(s)
    fps = re.search(r"([\d.]+) fps", proc.stderr)
    return duration, (float(fps.group(1)) if fps else None)


# ---------------------------------------------------------------- run dirs

def new_run_dir(out, name):
    base = Path(out).expanduser()
    base.mkdir(parents=True, exist_ok=True)
    stem = "%s-%s" % (re.sub(r"[^a-zA-Z0-9]+", "-", name).strip("-")[:40] or "run", time.strftime("%Y%m%d-%H%M%S"))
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
    # A .gitignore holding "*" keeps the whole run out of git in ANY repo, whatever that repo ignores.
    (run / ".gitignore").write_text("*\n")
    # A stub manifest means a run that fails halfway can still be deleted with `clean`.
    (run / "manifest.json").write_text(json.dumps({"tool": "video-capture", "status": "incomplete"}))
    log("run_dir: %s" % run)
    return run


def is_run_dir(path):
    try:
        return (path / MARKER).read_text() == MARKER_TEXT and (path / "manifest.json").is_file()
    except OSError:
        return False


def resolve_run(path_text, purpose):
    """Accept a run folder, or a folder that holds exactly one run (e.g. .noxa/<slug>/artifacts/reference)."""
    path = Path(path_text).expanduser()
    if is_run_dir(path):
        return path
    if path.is_dir():
        runs = sorted(p for p in path.iterdir() if p.is_dir() and not p.is_symlink() and is_run_dir(p))
        if len(runs) == 1:
            return runs[0]
        if len(runs) > 1:
            die("%s holds %d runs; pass the one to %s:\n  %s" % (path, len(runs), purpose, "\n  ".join(str(r) for r in runs)))
    die("%s is not a video-capture run and holds no run" % path)


def write_manifest(run, data):
    data.setdefault("status", "complete")
    (run / "manifest.json").write_text(json.dumps(data, indent=2))


# ---------------------------------------------------------------- frames

def tiled(video, run, folder, prefix, vf_pre, fps, width, cols, rows, max_images, warnings):
    """Run fps -> showinfo -> tile and return [(file, [times])]. Labels are the times of the frames FFmpeg
    actually placed in each tile, so a tile never gets a time it does not show and none is left unlabelled."""
    out_dir = run / folder
    out_dir.mkdir(exist_ok=True)
    chain = (vf_pre + "," if vf_pre else "") + (
        "fps=%s:round=up,showinfo,scale=%d:-2:flags=lanczos,tile=%dx%d:padding=4:margin=4:color=white"
        % (fps, width, cols, rows))
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-y", "-i", str(video), "-vf", chain,
                           "-frames:v", str(max_images), str(out_dir / (prefix + "_%03d.png"))],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT)
    if proc.returncode != 0:
        die("ffmpeg failed making %s: %s" % (folder, proc.stderr.strip()[-600:]), 3)
    times = [round(float(t), 3) for t in re.findall(r"pts_time:([\d.]+)", proc.stderr)]
    per = cols * rows
    files = sorted(out_dir.glob(prefix + "_*.png"))
    return [(f, times[i * per:(i + 1) * per]) for i, f in enumerate(files)]


def extract_frames(video, run, a, warnings):
    """Contact sheets (overview), key frames (scene changes), optional detail strips."""
    duration, fps = probe_video(video)
    out = {"duration_s": round(duration, 2), "source_fps": fps, "sheet_fps": a.sheet_fps}
    layout = lambda c, r: "%d across x %d down. Tile 1 is top left; count left to right, then down." % (c, r)

    out["sheets"] = [{"file": str(f.relative_to(run)), "start_s": t[0] if t else None, "tile_times_s": t,
                      "layout": layout(SHEET_COLS, SHEET_ROWS)}
                     for f, t in tiled(video, run, "sheets", "sheet", "", a.sheet_fps, a.tile_width,
                                       SHEET_COLS, SHEET_ROWS, 1000, warnings)]

    keys = run / "keys"
    keys.mkdir(exist_ok=True)
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-y", "-i", str(video), "-vf",
                           "select='eq(n\\,0)+gt(scene\\,%s)',showinfo,scale=960:-2" % a.key_threshold,
                           "-vsync", "vfr", "-frames:v", str(a.max_keys), str(keys / "key_%03d.png")],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT)
    if proc.returncode != 0:
        warnings.append("key frame extraction failed: %s" % proc.stderr.strip()[-200:])
    key_times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", proc.stderr)]
    key_files = sorted(keys.glob("key_*.png"))
    out["key_frames"] = [{"file": str(f.relative_to(run)), "t_s": round(key_times[i], 2) if i < len(key_times) else None}
                         for i, f in enumerate(key_files)]
    if len(key_files) >= a.max_keys:
        warnings.append("key_frames_capped: stopped at %d key frames. Raise --max-keys, or inspect a --window." % a.max_keys)

    window = parse_window(a.window)
    if window:
        start, end = window
        if start >= duration:
            warnings.append("--window starts at %.2f s but the video is only %.2f s long; no detail strip made." % (start, duration))
        else:
            end = min(end, duration)
            if fps and a.detail_fps > fps + 0.5:
                warnings.append("--detail-fps %.0f is above the video's %.0f fps; extra tiles repeat frames." % (a.detail_fps, fps))
            if fps:                                   # start on the frame that is on screen at `start`
                start = math.floor(start * fps + 1e-6) / fps
            wanted = int(round((end - start) * a.detail_fps))
            if wanted > 150:
                warnings.append("--window asks for %d frames; keeping the first 150. Use a shorter window." % wanted)
                end = start + 150 / float(a.detail_fps)
            imgs = tiled(video, run, "detail", "detail", "trim=start=%s:end=%s" % (start, end + 1e-3),
                         a.detail_fps, a.tile_width, 6, 4, 7, warnings)
            out["detail"] = {"fps": a.detail_fps, "start_s": round(start, 3), "end_s": round(end, 2),
                             "layout": layout(6, 4),
                             "images": [{"file": str(f.relative_to(run)), "tile_times_s": t} for f, t in imgs]}
    return out


def parse_window(text):
    if not text:
        return None
    m = re.match(r"^\s*([\d.]+)\s*-\s*([\d.]+)\s*$", text)
    if not m or float(m.group(2)) <= float(m.group(1)):
        die("--window must look like 2.0-3.5 (start-end in seconds)")
    return float(m.group(1)), float(m.group(2))


# ---------------------------------------------------------------- page probes

ANIM_PROBE = r"""
(() => {
  if (window !== window.top) return;              // iframes (ads, embeds) are not the page under test
  const push = window.__noxaPush;                 // keep our binding even if the page defines its own
  const log = window.__noxaAnim = { seen: {}, list: [], events: [] };
  const t0 = performance.now();
  const num = (v) => (v === Infinity ? 'infinite' : v);
  const path = (el) => {
    if (!el || !el.tagName) return String(el);
    const parts = [];
    for (let n = el, i = 0; n && n.tagName && i < 3; n = n.parentElement, i++) {
      let s = n.tagName.toLowerCase();
      if (n.id) { s += '#' + n.id; parts.unshift(s); break; }
      const cls = (typeof n.className === 'string' ? n.className : '').trim().split(/\s+/).filter(Boolean).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  // The value the page's CSS declares for this property or animation, read from computed style.
  const declared = (a, target) => {
    try {
      const cs = getComputedStyle(target);
      const pick = (list, i) => { const v = String(list || '').split(/,(?![^(]*\))/).map(s => s.trim()); return v[i % v.length]; };
      if (a.transitionProperty) {
        const props = String(cs.transitionProperty).split(',').map(s => s.trim());
        // Match the exact property, then its shorthand (background for background-color, inset for top...),
        // then `all`. Returns null only when nothing declared covers it.
        const name = a.transitionProperty;
        const shorthand = { top: 'inset', right: 'inset', bottom: 'inset', left: 'inset' }[name];
        let i = props.indexOf(name);
        if (i < 0 && shorthand) i = props.indexOf(shorthand);
        if (i < 0) i = props.findIndex(p => name.startsWith(p + '-') || (p === 'border-radius' && /radius$/.test(name)));
        if (i < 0) i = props.indexOf('all');
        if (i < 0) return null;
        return { duration: pick(cs.transitionDuration, i), delay: pick(cs.transitionDelay, i),
                 timing_function: pick(cs.transitionTimingFunction, i) };
      }
      if (a.animationName) {
        const names = String(cs.animationName).split(',').map(s => s.trim());
        const i = names.indexOf(a.animationName); if (i < 0) return null;
        return { duration: pick(cs.animationDuration, i), delay: pick(cs.animationDelay, i),
                 timing_function: pick(cs.animationTimingFunction, i), iterations: pick(cs.animationIterationCount, i),
                 direction: pick(cs.animationDirection, i) };
      }
    } catch (_) {}
    return null;
  };
  const take = () => {
    if (!document.getAnimations) return;
    for (const a of document.getAnimations()) {
      try {
        const e = a.effect; if (!e) continue;
        const tm = e.getTiming ? e.getTiming() : {};
        const kind = a.constructor ? a.constructor.name : 'Animation';
        const name = a.animationName || a.transitionProperty || a.id || '';
        const target = path(e.target);
        const key = [kind, name, target, tm.duration, tm.delay].join('|');
        if (log.seen[key] || log.list.length >= 300) continue;
        log.seen[key] = 1;
        let frames = [], total = 0;
        try {
          const all = e.getKeyframes(); total = all.length;
          frames = all.slice(0, 60).map(k => { const o = {}; for (const p in k) if (!['composite','computedOffset'].includes(p)) o[p] = k[p]; return o; });
        } catch (_) {}
        log.list.push({ kind, name, target, first_seen_ms: Math.round(performance.now() - t0),
          duration_ms: num(tm.duration), delay_ms: num(tm.delay), easing: tm.easing, iterations: num(tm.iterations),
          direction: tm.direction, fill: tm.fill, declared: e.target ? declared(a, e.target) : null,
          keyframes_total: total, keyframes_truncated: total > 60, keyframes: frames, page_url: location.href });
        try { push && push('anim', log.list[log.list.length - 1]); } catch (_) {}
      } catch (_) {}
    }
  };
  setInterval(take, 50);
  addEventListener('load', () => { try { push && push('libs', { page_url: location.href, libs: eval(LIBS) }); } catch (_) {} });
  for (const ev of ['animationstart', 'transitionrun']) {
    document.addEventListener(ev, (e) => {
      if (log.events.length < 500) {
        const rec = { type: ev, at_ms: Math.round(performance.now() - t0), target: path(e.target),
                      name: e.animationName || e.propertyName || '', page_url: location.href };
        log.events.push(rec);
        try { push && push('event', rec); } catch (_) {}
      }
      take();
    }, true);
  }
})();
"""

LIB_PROBE = r"""
(() => {
  const libs = [];
  const has = (k) => { try { return typeof window[k] !== 'undefined'; } catch (_) { return false; } };
  const check = { gsap: 'gsap', ScrollTrigger: 'ScrollTrigger', Lenis: 'Lenis', THREE: 'THREE (three.js / WebGL)',
    anime: 'anime.js', Swiper: 'Swiper', LocomotiveScroll: 'Locomotive Scroll', barba: 'Barba.js',
    lottie: 'Lottie', bodymovin: 'Lottie', Splitting: 'Splitting.js', AOS: 'AOS', Flickity: 'Flickity',
    jQuery: 'jQuery', Webflow: 'Webflow interactions', __NEXT_DATA__: 'Next.js', __next_f: 'Next.js (App Router)', Framer: 'Framer' };
  for (const k in check) if (has(k)) libs.push(check[k]);
  const srcs = Array.from(document.scripts).map(s => s.src.toLowerCase()).join(' ');
  const bySrc = { 'gsap': 'gsap', 'lenis': 'Lenis', 'framer-motion': 'Framer Motion', 'three': 'three.js',
    'lottie': 'Lottie', 'swiper': 'Swiper', 'locomotive': 'Locomotive Scroll', 'barba': 'Barba.js', 'aos': 'AOS' };
  for (const k in bySrc) if (srcs.includes(k) && !libs.includes(bySrc[k])) libs.push(bySrc[k] + ' (from script url)');
  if (document.querySelector('canvas')) libs.push('canvas element present (possible WebGL or 2D canvas effect)');
  if (document.documentElement.classList.contains('lenis') || document.querySelector('[data-lenis-prevent]')) libs.push('Lenis smooth scroll (from markup)');
  return libs;
})()
"""

# Only buttons INSIDE a consent banner are ever clicked, so QA of our own app never presses a real "OK".
# Decline first: accepting would tell the site's analytics that a consenting visitor arrived, when it was a bot.
COOKIE_PROBE = r"""
() => {
  const decline = ['decline', 'decline all', 'reject', 'reject all', 'deny', 'only necessary', 'necessary only',
                   'use necessary cookies only', 'refuse'];
  const accept = ['accept', 'accept all', 'allow all', 'i agree', 'agree', 'got it', 'ok'];
  const known = '#onetrust-banner-sdk,#CybotCookiebotDialog,.cc-window,#cookie-notice,#cookie-law-info-bar,#usercentrics-root,#didomi-host';
  const sel = known + ',[id*="cookie" i],[class*="cookie" i],[id*="consent" i],[class*="consent" i],'
            + '[aria-label*="cookie" i],[aria-label*="consent" i],[id*="gdpr" i],[class*="gdpr" i]';
  const visible = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const floating = (el) => { for (let n = el; n && n !== document.body; n = n.parentElement) {
    const p = getComputedStyle(n).position; if (p === 'fixed' || p === 'sticky') return true; } return false; };
  const banner = (el) => {
    if (el === document.body || el === document.documentElement || !visible(el)) return false;
    const r = el.getBoundingClientRect();
    if (r.width * r.height > 0.6 * innerWidth * innerHeight) return false;       // not the whole page
    if (el.matches(known)) return true;
    const dialog = el.matches('dialog,[role="dialog"],[role="alertdialog"],[aria-modal="true"]');
    return (dialog || floating(el)) && /cookie|consent/i.test(el.innerText || '');
  };
  let boxes = Array.from(document.querySelectorAll(sel)).filter(banner);
  boxes = boxes.filter(b => !boxes.some(o => o !== b && b.contains(o)));         // innermost only
  for (const words of [decline, accept]) {
    for (const box of boxes) {
      for (const b of box.querySelectorAll('button,[role="button"],a')) {
        const t = (b.innerText || b.getAttribute('aria-label') || '').trim().toLowerCase();
        if (words.includes(t) && visible(b)) { b.click(); return t; }
      }
    }
  }
  return null;
}
"""

# A real challenge page is short and has a telltale title. An article that merely mentions "captcha" is neither.
BLOCK_TITLES = ["just a moment", "attention required", "access denied", "verify you are human",
                "are you a robot", "security check", "ddos-guard"]
# Not bare "captcha": the standard reCAPTCHA notice ("protected by reCAPTCHA") sits on ordinary forms.
BLOCK_SIGNS = BLOCK_TITLES + ["checking your browser", "enable javascript and cookies to continue"]
SYNC_COLORS = {"start": (255, 0, 255), "loaded": (255, 255, 0), "end": (0, 255, 255)}


def flash_marker(page, which, video_width):
    """Paint a square in the top-left corner for about 200 ms and return the tool clock time it was on screen.

    Finding these flashes in the video ties the step clock to the video clock."""
    r, g, b = SYNC_COLORS[which]
    try:
        # A phone page with no viewport tag is laid out about 980px wide and shrunk into the video,
        # so size the square from the page's own layout width. It then shows as about 16 video pixels.
        page.evaluate("""([r,g,b,vw]) => new Promise(res => {
            const d = document.createElement('div');
            const px = Math.ceil(16 * Math.max(1, (document.documentElement.clientWidth || vw) / vw));
            d.id = '__noxa_sync';
            d.style.cssText = 'position:fixed;left:0;top:0;width:' + px + 'px;height:' + px + 'px;'
              + 'z-index:2147483647;pointer-events:none;background:rgb(' + r + ',' + g + ',' + b + ')';
            (document.body || document.documentElement).appendChild(d);
            requestAnimationFrame(() => requestAnimationFrame(res));
        })""", [r, g, b, video_width])
        on = time.monotonic()
        page.wait_for_timeout(200)
        page.evaluate("() => { const d = document.getElementById('__noxa_sync'); if (d) d.remove(); }")
        return on
    except Exception:
        return None


def find_markers(video, video_width):
    """Video time of each sync colour, read from a patch inside the square.

    A colour only counts if it appears and then goes away again within about 0.6 s, so a page whose own
    top-left corner happens to be magenta, yellow or cyan does not produce a false sync."""
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(video), "-vf", "crop=8:8:4:4,scale=1:1,showinfo",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    times = [float(t) for t in re.findall(rb"pts_time:([\d.]+)", proc.stderr)]
    data = proc.stdout
    n = min(len(data) // 3, len(times))
    match = {name: [all(abs(data[3 * i + j] - c[j]) < 60 for j in range(3)) for i in range(n)]
             for name, c in SYNC_COLORS.items()}
    found = {}
    for name, hits in match.items():
        i = 0
        while i < n:
            if hits[i] and i > 0 and not hits[i - 1]:      # a flash already on at frame 0 lost its start
                j = i
                while j < n and hits[j]:
                    j += 1
                if j < n and times[j - 1] - times[i] <= 0.6:    # a short flash, then gone
                    found[name] = times[i]
                    break
                i = j
            i += 1
    return found


def sync_timeline(video, marks, t0, timeline, warnings, video_width):
    found = find_markers(video, video_width)
    anchor = next((k for k in ("loaded", "start") if k in found and marks.get(k)), None)
    if not anchor:
        warnings.append("Could not find the sync marker in the video, so step times are tool-clock times and "
                        "can be off by a second or more. Find each moment in the frames instead.")
        return {"synced": False, "note": "NOT synced to the video; times can be off by a second or more"}
    offset = found[anchor] - (marks[anchor] - t0)
    for t in timeline:
        for k in ("t_s", "action_s", "action_end_s"):
            if isinstance(t.get(k), (int, float)):
                t[k] = round(t[k] + offset, 2)
    out = {"synced": True, "anchor": anchor, "offset_s": round(offset, 3),
           "raw": {"video_s": {k: round(v, 3) for k, v in found.items()},
                   "tool_s": {k: round(v - t0, 3) for k, v in marks.items() if v}}}
    if "end" in found and marks.get("end"):
        drift = found["end"] - ((marks["end"] - t0) + offset)
        out["drift_s"] = round(drift, 3)
        if abs(drift) > 0.3:
            warnings.append("Clock drift of %.2f s by the end of the recording. Late step times are less exact." % drift)
    out["note"] = ("times are VIDEO times, good to about 0.1 s. `action_s` is when the action happened (for move, "
                   "sweep and scroll, when it started; `action_end_s` is when it ended). `t_s` is when the step began. "
                   "Look up to 0.1 s either side of action_s for the first changed frame. A coloured square flashes "
                   "in the top-left corner for about 0.2 s at the start, after load, and at the end. Ignore it.")
    return out


# ---------------------------------------------------------------- record

ANIM_PROBE = ANIM_PROBE.replace("eval(LIBS)", "eval(%s)" % json.dumps(LIB_PROBE))


def do_steps(page, steps, dwell_ms, t0, timeline, warnings, max_seconds):
    now = lambda: round(time.monotonic() - t0, 2)
    for raw in steps:
        if time.monotonic() - t0 > max_seconds:
            timeline.append({"t_s": now(), "step": raw, "status": "skipped: --max-seconds reached"})
            warnings.append("STEP SKIPPED: %s (--max-seconds reached). Raise --max-seconds." % raw)
            continue
        kind, _, arg = raw.partition(":")
        kind = kind.strip().lower()
        entry = {"t_s": now(), "step": raw, "status": "ok"}
        try:
            if kind == "wait":
                page.wait_for_timeout(int(arg or 1000))
            elif kind in ("hover", "click", "press", "move", "sweep"):
                if kind in ("move", "sweep"):
                    entry["action_s"] = now()
                if kind == "hover":
                    page.hover(arg, timeout=5000)           # scrolls the element into view first
                elif kind == "click":
                    page.click(arg, timeout=5000)
                elif kind == "press":
                    page.keyboard.press(arg)
                elif kind == "move":
                    x, y = [float(v) for v in arg.split(",")]
                    page.mouse.move(x, y, steps=20)
                else:
                    vp = page.viewport_size or {"width": 1440, "height": 900}
                    w, h = vp["width"], vp["height"]
                    for (x, y) in [(w * .1, h * .2), (w * .9, h * .3), (w * .5, h * .8), (w * .15, h * .6), (w * .85, h * .7)]:
                        page.mouse.move(x, y, steps=25)
                        page.wait_for_timeout(120)
                if kind in ("move", "sweep"):
                    entry["action_end_s"] = now()
                else:
                    entry["action_s"] = now()
                page.wait_for_timeout(dwell_ms)
            elif kind == "scroll":
                mode = arg or "tour"
                if mode not in ("tour", "fast", "bottom", "top") and not re.match(r"^-?\d+$", mode):
                    raise ValueError("unknown scroll mode '%s' (use tour, fast, bottom, top, or a pixel count)" % mode)
                entry["action_s"] = now()
                entry["status"] = scroll(page, mode, t0, max_seconds)
                entry["action_end_s"] = now()
                if entry["status"].startswith("stopped"):
                    warnings.append("SCROLL STOPPED EARLY: %s (%s)." % (raw, entry["status"][9:]))
            else:
                raise ValueError("unknown step kind '%s'" % kind)
        except Exception as e:  # a missing selector must not kill the recording
            entry["status"] = "failed: %s" % str(e).splitlines()[0][:160]
            warnings.append("STEP FAILED: %s (%s). The video does not show this step." % (raw, entry["status"][8:]))
        timeline.append(entry)


SCROLLER_JS = r"""
(() => {
  const scrolls = (el) => { const oy = getComputedStyle(el).overflowY;
    return /(auto|scroll|overlay)/.test(oy) && el.scrollHeight > el.clientHeight + 4; };
  const doc = document.scrollingElement || document.documentElement;
  let pick = null;
  // 1. An inner panel under the centre of the screen that fills most of it (an app shell). A small code box does not count.
  for (let el = document.elementFromPoint(innerWidth / 2, innerHeight / 2); el && el !== document.body && el !== document.documentElement; el = el.parentElement) {
    if (scrolls(el)) { const r = el.getBoundingClientRect();
      if (r.width >= 0.5 * innerWidth && r.height >= 0.5 * innerHeight) { pick = el; break; } }
  }
  // 2. A <body> that scrolls on its own (html and body both fixed to the screen height).
  if (!pick && document.body && scrolls(document.body)) pick = document.body;
  // 3. The document.
  if (!pick) pick = doc;
  const end = (el) => el.scrollTop + el.clientHeight >= el.scrollHeight - 4;
  const docScrollable = doc.scrollHeight > doc.clientHeight + 4;
  return [Math.round(pick.scrollTop) + ':' + Math.round(doc.scrollTop), end(pick) && (pick === doc || !docScrollable || end(doc))];
})()
"""


def scroll(page, mode, t0, max_seconds):
    """Real wheel events in small steps, so scroll-driven effects (Lenis, ScrollTrigger) fire as for a person.

    Returns how the scroll ended, for the timeline."""
    if mode == "top":
        page.mouse.wheel(0, -100000)
        page.wait_for_timeout(1200)
        return "ok"
    if re.match(r"^-?\d+$", mode):
        target, moved = int(mode), 0
        stepsz = 120 if target > 0 else -120
        while abs(moved) < abs(target):
            page.mouse.wheel(0, stepsz)
            moved += stepsz
            page.wait_for_timeout(40)
        page.wait_for_timeout(900)
        return "ok"
    vp = page.viewport_size or {"width": 1440, "height": 900}
    page.mouse.move(vp["width"] / 2, vp["height"] / 2)
    last, stuck = None, 0
    pause = 650 if mode == "tour" else 250      # tour pauses so reveals can play; fast and bottom do not
    while time.monotonic() - t0 < max_seconds:
        for _ in range(5):                       # about 600 px per burst
            page.mouse.wheel(0, 120)
            page.wait_for_timeout(45)
        page.wait_for_timeout(pause)
        y, at_end = page.evaluate(SCROLLER_JS)
        if at_end:
            page.wait_for_timeout(1000)
            return "ok: reached the bottom"
        stuck = stuck + 1 if y == last else 0
        last = y
        if stuck >= 4:                           # a custom scroller that wheel events do not move
            page.wait_for_timeout(600)
            return "stopped: the page stopped moving before the bottom"
    return "stopped: --max-seconds reached before the bottom"


def cmd_record(a):
    from playwright.sync_api import sync_playwright

    if not re.match(r"^https?://", a.url):
        die("record only takes http:// or https:// URLs")
    parse_window(a.window)
    if a.headed:
        ensure_headed_browser()
    host = re.sub(r"^https?://", "", a.url).split("/")[0]
    run = new_run_dir(a.out, a.name or host)
    raw = run / "raw"
    raw.mkdir()
    steps = a.step or ["scroll:tour"]
    timeline, warnings = [], []
    main_status, main_headers, load_failed, blocked, page_error = None, {}, False, False, False
    local = bool(LOCAL_RE.match(a.url))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not a.headed)
        ctx_opts = {"record_video_dir": str(raw), "reduced_motion": "reduce" if a.reduced_motion else "no-preference",
                    "color_scheme": a.color_scheme}
        if a.device:
            if a.device not in p.devices:
                shutil.rmtree(str(run), ignore_errors=True)
                die("unknown --device. Try e.g. 'iPhone 14', 'Pixel 7', 'iPad Pro 11'")
            ctx_opts.update(p.devices[a.device])
            vp = p.devices[a.device]["viewport"]
        else:
            vp = {"width": a.width, "height": a.height}
            ctx_opts["viewport"] = vp
        ctx_opts["record_video_size"] = vp
        ctx = browser.new_context(**ctx_opts)
        collected = {"list": [], "events": []}

        page_libs = {}

        def push(kind, rec):
            if kind == "libs":
                page_libs[rec.get("page_url", "?")] = rec.get("libs", [])
                return
            bucket = collected["list" if kind == "anim" else "events"]
            if len(bucket) < 1000:
                bucket.append(rec)

        ctx.expose_function("__noxaPush", push)
        ctx.add_init_script(ANIM_PROBE)
        page = ctx.new_page()
        t0 = time.monotonic()
        now = lambda: round(time.monotonic() - t0, 2)
        marks = {"start": flash_marker(page, "start", vp["width"])}
        try:
            resp = page.goto(a.url, wait_until="load", timeout=45000)
            if resp:
                main_status, main_headers = resp.status, {k.lower(): v for k, v in resp.headers.items()}
        except Exception as e:
            msg = str(e).splitlines()[0][:200]
            if main_status is None and any(code in msg for code in UNREACHABLE):
                load_failed = True
                warnings.append("LOAD FAILED: %s. Nothing was listening, so nothing was recorded. Is the dev server running?" % msg)
            elif main_status is None and ("ERR_" in msg or "NS_ERROR" in msg):
                page_error = True
                warnings.append("PAGE ERROR: %s. The server answered but this route failed to load." % msg)
            else:
                warnings.append("page did not finish loading within 45 s: %s" % msg)
        timeline.append({"t_s": now(), "step": "page loaded", "status": str(main_status)})
        mitigated = main_headers.get("x-vercel-mitigated") or main_headers.get("cf-mitigated")
        if main_status and main_status >= 400 and not mitigated:
            if local and main_status in (401, 403):
                warnings.append("AUTH REQUIRED: HTTP %d. This route needs a login the tool cannot provide; the "
                                "steps ran on the page it got. Record a signed-in state yourself and use `frames`." % main_status)
            elif local or main_status not in (401, 403, 429, 503):
                page_error = True
                warnings.append("PAGE ERROR: HTTP %d. The page is an error page, so nothing useful was recorded. "
                                "Check the route, or the server's error." % main_status)

        if not load_failed and not page_error:
            marks["loaded"] = flash_marker(page, "loaded", vp["width"])
            settle_at = now()
            page.wait_for_timeout(a.settle)
            timeline.append({"t_s": settle_at, "step": "settle %dms (intro, preloader)" % a.settle, "status": "ok"})
            body = ""
            try:
                body = (page.title() + " " + page.inner_text("body")[:2000]).lower()
            except Exception:
                pass
            title = ""
            try:
                title = page.title().lower()
            except Exception:
                pass
            signs = [s for s in BLOCK_TITLES if s in title] + [s for s in BLOCK_SIGNS if len(body) < 700 and s in body]
            if mitigated or (not local and (signs or (main_status or 200) in (401, 403, 429, 503))):
                blocked = True
                warnings.append("BLOCKED: the site served a bot check or an error (status %s%s). No steps were run. "
                                "Do not try to get past it. Ask the user to record the effect themselves and use "
                                "`frames <video>`." % (main_status, ", '" + signs[0] + "'" if signs else ""))

        if not load_failed and not blocked and not page_error:
            if not a.keep_banners and not local:
                try:
                    hit = page.evaluate(COOKIE_PROBE)
                except Exception:
                    hit = None
                if hit:
                    at = now()
                    page.wait_for_timeout(500)
                    timeline.append({"t_s": at, "action_s": at, "step": "clicked '%s' in the cookie banner" % hit, "status": "ok"})
            do_steps(page, steps, a.dwell, t0, timeline, warnings, a.max_seconds)
            marks["end"] = flash_marker(page, "end", vp["width"])

        try:
            page.wait_for_timeout(150)          # let the last pushes arrive
        except Exception:
            pass
        anim = collected
        for url_libs in page_libs.values():                  # libraries from every page visited, not just the last
            for lib in url_libs:
                if lib not in libs:
                    libs.append(lib)
        try:
            libs = page.evaluate(LIB_PROBE) if not load_failed else []
        except Exception:
            libs = []
        if not collected["list"] and not collected["events"]:     # push unavailable: fall back to the final page
            try:
                fb = page.evaluate("window.__noxaAnim ? {list: window.__noxaAnim.list, events: window.__noxaAnim.events} : null")
                if fb:
                    collected["list"], collected["events"] = fb["list"], fb["events"]
            except Exception:
                pass
        video = page.video
        ctx.close()
        browser.close()
        src = Path(video.path())

    final = run / "video.webm"
    shutil.move(str(src), str(final))
    shutil.rmtree(str(raw), ignore_errors=True)

    sync = sync_timeline(final, marks, t0, timeline, warnings, vp["width"])
    (run / "animations.json").write_text(json.dumps(anim, indent=2, allow_nan=False))
    if not load_failed and not blocked and not page_error and not anim["list"] and not anim["events"]:
        warnings.append("No CSS or Web Animations were reported. If the video shows motion, it is driven by "
                        "JavaScript (for example GSAP, Lenis, canvas, WebGL). Read the timing from the frames.")

    frames = extract_frames(final, run, a, warnings)
    manifest = {"tool": "video-capture", "mode": "record", "url": a.url, "http_status": main_status,
                "load_failed": load_failed, "blocked": blocked, "page_error": page_error, "local": local,
                "libraries_by_page": page_libs,
                "animation_times_note": "first_seen_ms and at_ms in animations.json are milliseconds since THAT page "
                                        "started loading (they restart on navigation). They are not video times.",
                "viewport": vp, "device": a.device, "reduced_motion": a.reduced_motion,
                "color_scheme": a.color_scheme, "video": "video.webm", "timeline": timeline,
                "timeline_note": sync["note"], "sync": sync,
                "animations_file": "animations.json", "animations_count": len(anim["list"]),
                "libraries_detected": libs, "warnings": warnings}
    manifest.update(frames)
    write_manifest(run, manifest)
    summarize(run, manifest)
    if load_failed:
        sys.exit(EXIT_LOAD_FAILED)
    if blocked:
        sys.exit(EXIT_BLOCKED)
    if page_error:
        sys.exit(EXIT_PAGE_ERROR)


def cmd_frames(a):
    video = Path(a.video).expanduser()
    if not video.is_file():
        die("no such video: %s" % video)
    parse_window(a.window)
    run = new_run_dir(a.out, a.name or video.stem)
    src = video
    if a.copy:
        src = run / ("video" + video.suffix.lower())
        shutil.copy2(str(video), str(src))
    warnings = []
    frames = extract_frames(src, run, a, warnings)
    manifest = {"tool": "video-capture", "mode": "frames", "source_video": str(video.resolve()),
                "video": src.name if a.copy else None, "warnings": warnings}
    manifest.update(frames)
    write_manifest(run, manifest)
    summarize(run, manifest)


def screen_input(a):
    ff = ffmpeg_exe()
    if sys.platform == "darwin":
        listing = subprocess.run([ff, "-hide_banner", "-f", "avfoundation", "-list_devices", "true", "-i", ""],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT).stderr
        if "Unknown input format" in listing:
            die("this FFmpeg build has no macOS screen capture. Record with QuickTime (Cmd+Shift+5) and use `frames <video>`.")
        m = re.search(r"\[(\d+)\] Capture screen %d" % a.display, listing)
        if not m:
            die("no screen %d found. If the list below is empty, give your terminal app (for example Visual Studio "
                "Code) Screen Recording permission in System Settings > Privacy & Security, then restart it.\n%s"
                % (a.display, listing[-600:]))
        return ["-f", "avfoundation", "-framerate", str(a.fps), "-capture_cursor", "1", "-i", "%s:none" % m.group(1)], a.display
    if IS_WIN:
        return ["-f", "gdigrab", "-framerate", str(a.fps), "-draw_mouse", "1", "-i", "desktop"], "all displays"
    display = os.environ.get("DISPLAY")
    if not display:
        die("no DISPLAY set; screen capture needs a desktop session. Record the screen yourself and use `frames <video>`.")
    return ["-f", "x11grab", "-framerate", str(a.fps), "-draw_mouse", "1", "-i", display], "all displays"


def cmd_screen(a):
    # Recording the screen captures whatever is on it: messages, email, passwords. The user turns this on
    # for one command by typing it themselves, e.g.  ! NOXA_ALLOW_SCREEN=1 python3 capture.py screen ...
    if os.environ.get("NOXA_ALLOW_SCREEN") != "1":
        die("screen recording is off. It records everything on the screen, so only the user may turn it on, by "
            "running the command themselves with NOXA_ALLOW_SCREEN=1 in front. Agents: do not set this yourself.", 7)
    ff = ffmpeg_exe()
    grab, which = screen_input(a)
    run = new_run_dir(a.out, a.name or "screen")
    out = run / "video.mp4"
    log("recording the screen for %ss ..." % a.seconds)
    run_ffmpeg(grab + ["-t", str(a.seconds), "-vf", "scale=1600:-2", "-pix_fmt", "yuv420p", str(out)])
    warnings = []
    frames = extract_frames(out, run, a, warnings)
    probe = subprocess.run([ff, "-hide_banner", "-i", str(out), "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                            "-frames:v", "1", "-f", "null", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT).stderr
    yavg = re.findall(r"YAVG=([\d.]+)", probe)
    if yavg and float(yavg[0]) < 2:
        warnings.append("The first frame is black. Screen Recording permission is probably missing for your terminal app.")
    manifest = {"tool": "video-capture", "mode": "screen", "platform": sys.platform, "display": which,
                "seconds": a.seconds, "video": "video.mp4", "warnings": warnings}
    manifest.update(frames)
    write_manifest(run, manifest)
    summarize(run, manifest)


def cmd_compare(a):
    runs = [resolve_run(a.run_a, "compare"), resolve_run(a.run_b, "compare")]
    vids = []
    for r in runs:
        m = json.loads((r / "manifest.json").read_text())
        v = (r / m["video"]) if m.get("video") else Path(m.get("source_video", ""))
        if not v.is_file():
            die("the video for %s is missing" % r)
        vids.append(v)
    run = new_run_dir(a.out, a.name or "compare")
    sheets = run / "sheets"
    sheets.mkdir()
    fps = a.sheet_fps
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-y", "-i", str(vids[0]), "-i", str(vids[1]), "-filter_complex",
                           "[0:v]fps=%s:round=up,scale=-2:%d,setsar=1[a];[1:v]fps=%s:round=up,scale=-2:%d,setsar=1[b];"
                           "[a][b]hstack=inputs=2:shortest=1,showinfo,tile=1x4:padding=6:margin=6:color=white"
                           % (fps, a.height, fps, a.height), "-frames:v", "500", str(sheets / "compare_%03d.png")],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, **TXT)
    if proc.returncode != 0:
        die("ffmpeg failed: %s" % proc.stderr.strip()[-600:], 3)
    row_times = [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", proc.stderr)]
    files = sorted(sheets.glob("compare_*.png"))
    manifest = {"tool": "video-capture", "mode": "compare", "left": str(runs[0]), "right": str(runs[1]),
                "layout": "each sheet has 4 rows; each row is one moment, LEFT = first run, RIGHT = second run",
                "sheet_fps": fps, "warnings": ["Both videos are aligned from their own start. If one site loads slower, "
                                               "matching moments can be a second or more apart. Match moments by what "
                                               "is on screen, not by row number."],
                "sheets": [{"file": str(f.relative_to(run)), "row_times_s": row_times[i * 4:(i + 1) * 4]}
                           for i, f in enumerate(files)]}
    write_manifest(run, manifest)
    summarize(run, manifest)


def cmd_clean(a):
    given = Path(a.run_dir).expanduser()
    if given.is_symlink():
        die("refusing to delete %s: it is a symlink" % given)
    target = given.resolve()
    home = Path.home().resolve()
    if target in (home, Path(target.anchor)) or len(target.parts) < 3:
        die("refusing to delete %s" % target)
    if not is_run_dir(target):
        # A parent such as .noxa/<slug>/artifacts/reference that holds exactly one run: delete that run only.
        runs = sorted(p for p in target.iterdir() if p.is_dir() and not p.is_symlink() and is_run_dir(p)) if target.is_dir() else []
        if len(runs) != 1:
            die("refusing to delete %s: it is not a video-capture run (needs both the %s marker and manifest.json)%s"
                % (target, MARKER, "" if not runs else "; it holds %d runs, pass one of them" % len(runs)))
        target = runs[0]
    shutil.rmtree(str(target))
    print(json.dumps({"deleted": str(target)}))


def cmd_setup(a):
    subprocess.call([sys.executable, "-m", "playwright", "install", "chromium", "--only-shell"])
    print(json.dumps({"tool_home": str(TOOL_HOME), "ready": READY.exists(), "pins": PINS, "ffmpeg": ffmpeg_exe(),
                      "python": sys.executable}, indent=2))


def summarize(run, m):
    """A short JSON summary on stdout; manifest.json has the full detail."""
    out = {"run_dir": str(run), "manifest": str(run / "manifest.json"), "duration_s": m.get("duration_s"),
           "sheets": [str(run / s["file"]) for s in m.get("sheets", [])],
           "key_frames": len(m.get("key_frames", [])), "warnings": m.get("warnings", [])}
    if m.get("detail"):
        out["detail"] = [str(run / d["file"]) for d in m["detail"]["images"]]
    if m.get("mode") == "record":
        out["synced"] = m.get("sync", {}).get("synced")
        out["libraries_detected"] = m.get("libraries_detected", [])
        out["animations_count"] = m.get("animations_count", 0)
    print(json.dumps(out, indent=2))


def frame_args(sp, out_required=True):
    sp.add_argument("--out", required=out_required,
                    help="REQUIRED. Parent folder for the run: the session scratchpad for ad hoc work, "
                         ".noxa/<slug>/artifacts/video for pipeline runs, .noxa/<slug>/artifacts/reference for a reference")
    sp.add_argument("--name", help="short name for the run folder")
    sp.add_argument("--sheet-fps", type=float, default=4, help="frames per second on the overview sheets (default 4)")
    sp.add_argument("--tile-width", type=int, default=480, help="width of each tile in pixels (default 480)")
    sp.add_argument("--key-threshold", default="0.03", help="scene change needed to keep a key frame, 0 to 1 (default 0.03)")
    sp.add_argument("--max-keys", type=int, default=40, help="most key frames to keep (default 40)")
    sp.add_argument("--window", help="seconds to inspect frame by frame, e.g. 2.0-3.5")
    sp.add_argument("--detail-fps", type=float, default=25, help="frame rate inside --window (default 25)")


def main():
    ap = argparse.ArgumentParser(prog="capture.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup", help="install or check dependencies")

    r = sub.add_parser("record", help="record a website")
    r.add_argument("url")
    r.add_argument("--step", action="append", help="repeatable, in order: wait:MS, hover:SEL, click:SEL, press:KEY, "
                   "move:X,Y, sweep, scroll:tour|fast|bottom|top|PIXELS  (default: scroll:tour)")
    r.add_argument("--width", type=int, default=1440)
    r.add_argument("--height", type=int, default=900)
    r.add_argument("--device", help="phone or tablet preset, e.g. 'iPhone 14'")
    r.add_argument("--settle", type=int, default=2500, help="ms to wait after load for intros and preloaders (default 2500)")
    r.add_argument("--dwell", type=int, default=1200, help="ms to hold after each hover, click, press, move or sweep (default 1200)")
    r.add_argument("--max-seconds", type=float, default=60, help="no new step starts after this many seconds (default 60)")
    r.add_argument("--reduced-motion", action="store_true", help="record with prefers-reduced-motion: reduce")
    r.add_argument("--color-scheme", choices=["light", "dark", "no-preference"], default="light")
    r.add_argument("--keep-banners", action="store_true", help="do not touch cookie banners")
    r.add_argument("--headed", action="store_true", help="show the browser window (installs full Chromium on first use)")
    frame_args(r)

    f = sub.add_parser("frames", help="extract frames from an existing video")
    f.add_argument("video")
    f.add_argument("--copy", action="store_true", help="copy the video into the run folder")
    frame_args(f)

    s = sub.add_parser("screen", help="record the screen; only the user may enable it (NOXA_ALLOW_SCREEN=1)")
    s.add_argument("--seconds", type=float, default=10)
    s.add_argument("--display", type=int, default=0, help="macOS only; Windows and Linux record all displays")
    s.add_argument("--fps", type=int, default=30)
    frame_args(s)

    c = sub.add_parser("compare", help="two runs side by side")
    c.add_argument("run_a")
    c.add_argument("run_b")
    c.add_argument("--out", required=True, help="REQUIRED. Parent folder for the comparison run")
    c.add_argument("--name")
    c.add_argument("--sheet-fps", type=float, default=4)
    c.add_argument("--height", type=int, default=360, help="row height in pixels (default 360)")

    k = sub.add_parser("clean", help="delete a run folder")
    k.add_argument("run_dir")

    a = ap.parse_args()
    {"setup": cmd_setup, "record": cmd_record, "frames": cmd_frames, "screen": cmd_screen,
     "compare": cmd_compare, "clean": cmd_clean}[a.cmd](a)


if __name__ == "__main__":
    if len(sys.argv) > 1 and (sys.argv[1] == "clean" or "-h" in sys.argv or "--help" in sys.argv):
        main()                              # these need no dependencies
    else:
        bootstrap()
        main()
