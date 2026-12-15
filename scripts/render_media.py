#!/usr/bin/env python3
"""Render standalone HTML animations from visuals/ into crisp MP4 videos, GIFs, and PNG posters in build/media/."""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VISUALS_DIR = ROOT / "visuals"
OUT_DIR = ROOT / "build" / "media"

THEME_CSS = """
:root {
  --background: #0b1120;
  --card: #131c31;
  --card-border: #253352;
  --border: #334155;
  --foreground: #f8fafc;
  --muted-foreground: #94a3b8;
  --primary: #38bdf8;
  --primary-foreground: #0b1120;
  --success: #4ade80;
  --warning: #fbbf24;
  --error: #f87171;
  --destructive: #f87171;
}
html, body {
  background: #0b1120 !important;
  color: #f8fafc !important;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
  margin: 0 !important;
  padding: 12px !important;
  box-sizing: border-box;
}
/* Clean fallback helpers in case CDN Tailwind is blocked offline */
.flex { display: flex; }
.flex-wrap { flex-wrap: wrap; }
.items-center { align-items: center; }
.justify-between { justify-content: space-between; }
.gap-1 { gap: 4px; }
.gap-2 { gap: 8px; }
.gap-3 { gap: 12px; }
.grid { display: grid; }
.grid-cols-1 { grid-template-columns: repeat(1, minmax(0, 1fr)); }
.grid-cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.grid-cols-3, .sm\\:grid-cols-3, .md\\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.space-y-1\\.5 > * + * { margin-top: 6px; }
.space-y-2 > * + * { margin-top: 8px; }
.space-y-3 > * + * { margin-top: 12px; }
.py-1\\.5 { padding-top: 6px; padding-bottom: 6px; }
.pb-1 { padding-bottom: 4px; }
.px-2 { padding-left: 8px; padding-right: 8px; }
.py-0\\.5 { padding-top: 2px; padding-bottom: 2px; }
.p-2 { padding: 8px; }
.p-3 { padding: 12px; }
.rounded { border-radius: 4px; }
.rounded-lg { border-radius: 8px; }
.border { border: 1px solid var(--border); }
.border-b { border-bottom: 1px solid var(--card-border); }
.text-xs { font-size: 12px; line-height: 16px; }
.text-sm { font-size: 14px; line-height: 20px; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
.font-mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
.mx-auto { margin-left: auto; margin-right: auto; }
.block { display: block; }
.w-full { width: 100%; }
.max-w-\\[600px\\] { max-width: 600px; }
button {
  background: #1e293b;
  color: #f8fafc;
  border: 1px solid #334155;
  border-radius: 6px;
  padding: 3px 8px;
  font-size: 11.5px;
  font-weight: 600;
}
button#toggleBtn { display: none !important; }
"""

# (output_slug, source_html, duration_sec, fps, scripted_clicks[(time_sec, selector_or_text)])
CLIPS = [
    ("01_silicon_crystal", "silicon_crystal_3d.html", 5.0, 20, []),
    ("02_doping_atoms", "doping_atoms_movie.html", 5.5, 20, []),
    ("03_pb_forward", "pb_forward_loop.html", 4.0, 20, []),
    ("04_pb_reverse", "pb_reverse_loop.html", 4.0, 20, []),
    ("05_nmos_bare", "nmos_bare_loop.html", 3.5, 20, []),
    ("06_nmos_off", "nmos_off_loop.html", 4.0, 20, []),
    ("07_nmos_on", "nmos_on_loop.html", 4.0, 20, []),
    ("08_pmos_off", "pmos_off_loop.html", 4.0, 20, []),
    ("09_pmos_on", "pmos_on_loop.html", 4.0, 20, []),
    ("10_pmos_nmos_cups", "pmos_nmos_cups_movie.html", 6.0, 20, []),
    ("11_floating_wire", "floating_wire_demo.html", 6.5, 16, [
        (0.5, "text=Wave Hand Near Wire"),
        (3.2, "text=2 Switches (CMOS)"),
        (4.5, "text=Wave Hand Near Wire"),
    ]),
    ("12_cmos_shared_io_valves", "cmos_shared_io_valves.html", 4.5, 16, []),
    ("13_cmos_forbidden_zone", "cmos_forbidden_zone.html", 7.2, 16, [
        (0.2, "text=0V"),
        (2.0, "text=1.65V (!)"),
        (4.8, "text=3.3V"),
    ]),
    ("14_cmos_on_one_wafer", "cmos_on_one_wafer.html", 4.0, 16, []),
    ("15_gate_not_2t", "gate_not_2t.html", 5.2, 20, []),
    ("16_nand_00", "nand_case_00.html", 3.5, 20, []),
    ("17_nand_01", "nand_case_01.html", 3.5, 20, []),
    ("18_nand_10", "nand_case_10.html", 3.5, 20, []),
    ("19_nand_11", "nand_case_11.html", 3.5, 20, []),
    ("20_and_6t", "and_case_11.html", 3.5, 20, []),
    ("21_xor_why_inverters", "xor_why_inverters.html", 4.0, 20, []),
    ("22_xor_step_by_step", "xor_step_by_step.html", 8.8, 12, [
        (0.1, "text=Step 1 (2T)"),
        (2.2, "text=Step 2 (8T)"),
        (4.4, "text=Step 3 (10T)"),
        (6.6, "text=Step 4 (12T)"),
    ]),
    ("23_xor_4_lanes", "xor_lego_build.html", 9.6, 16, [
        (0.1, "text=A=0, B=0"),
        (2.4, "text=A=0, B=1"),
        (4.8, "text=A=1, B=0"),
        (7.2, "text=A=1, B=1"),
    ]),
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server(directory: Path):
    handler = lambda *args, **kwargs: QuietHandler(*args, directory=str(directory), **kwargs)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def encode_media(frames_dir: Path, slug: str, fps: int):
    mp4_path = OUT_DIR / f"{slug}.mp4"
    gif_path = OUT_DIR / f"{slug}.gif"
    png_path = OUT_DIR / f"{slug}.png"

    pattern = str(frames_dir / "frame_%04d.png")
    # Save first/middle crisp PNG poster too
    all_frames = sorted(frames_dir.glob("frame_*.png"))
    if all_frames:
        shutil.copy2(all_frames[len(all_frames) // 3], png_path)

    # Encode H.264 MP4 (even dimensions guaranteed via pad/scale filter)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", pattern,
        "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=#0b1120",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-movflags", "+faststart",
        str(mp4_path),
    ], check=True)

    # Encode crisp looping GIF (palettegen + paletteuse, max width 720px for fast web load)
    palette = frames_dir / "palette.png"
    gif_fps = min(fps, 15)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", pattern,
        "-vf", f"fps={gif_fps},scale=min(720\\,iw):-1:flags=lanczos,palettegen=stats_mode=diff",
        str(palette),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", pattern,
        "-i", str(palette),
        "-lavfi", f"fps={gif_fps},scale=min(720\\,iw):-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3",
        "-loop", "0",
        str(gif_path),
    ], check=True)

    return mp4_path.stat().st_size, gif_path.stat().st_size


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", help="Only render clips whose slug contains one of these substrings")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    httpd, port = start_server(VISUALS_DIR)

    selected = CLIPS
    if args.only:
        selected = [c for c in CLIPS if any(tok in c[0] for tok in args.only)]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            headless=True,
            args=["--no-sandbox", "--disable-gpu-sandbox"],
        )
        context = browser.new_context(viewport={"width": 660, "height": 520}, device_scale_factor=2)
        # Abort external requests so rendering never hangs offline
        context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(f"http://127.0.0.1:{port}") else route.abort())

        for slug, html_file, duration, fps, clicks in selected:
            page = context.new_page()
            url = f"http://127.0.0.1:{port}/{html_file}"
            page.goto(url, wait_until="domcontentloaded")
            page.add_style_tag(content=THEME_CSS)
            page.evaluate("window.dispatchEvent(new Event('themechange'))")
            page.wait_for_timeout(180)

            # Measure true rendered height tightly
            base_w = 820 if "shared_io_valves" in slug else 640
            page.set_viewport_size({"width": base_w, "height": 520})
            page.wait_for_timeout(80)
            dims = page.evaluate("""(baseW) => {
                const body = document.body;
                const rect = body.getBoundingClientRect();
                const h = Math.max(body.scrollHeight, Math.ceil(rect.height));
                const w = Math.max(baseW, Math.min(860, body.scrollWidth));
                return { w, h: Math.min(640, Math.max(180, h)) };
            }""", base_w)
            page.set_viewport_size({"width": int(dims["w"]), "height": int(dims["h"])})
            page.evaluate("window.dispatchEvent(new Event('themechange'))")
            page.wait_for_timeout(120)

            n_frames = int(round(duration * fps))
            click_idx = 0
            click_schedule = sorted(clicks, key=lambda x: x[0])

            with tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                t_start = time.monotonic()
                for i in range(n_frames):
                    sim_t = i / fps
                    while click_idx < len(click_schedule) and sim_t >= click_schedule[click_idx][0]:
                        sel = click_schedule[click_idx][1]
                        try:
                            page.locator(sel).first.click(timeout=500)
                        except Exception:
                            pass
                        click_idx += 1

                    # Pace capture roughly in real time so requestAnimationFrame advances smoothly
                    target_real = t_start + sim_t
                    now = time.monotonic()
                    if target_real > now:
                        time.sleep(target_real - now)

                    page.screenshot(path=str(tmp_path / f"frame_{i:04d}.png"))

                mp4_sz, gif_sz = encode_media(tmp_path, slug, fps)
                print(f"[OK] {slug:28s} ({dims['w']}x{dims['h']} @2x) -> MP4 {mp4_sz/1024:5.1f} KB | GIF {gif_sz/1024:5.1f} KB", flush=True)

            page.close()

        browser.close()
    httpd.shutdown()


if __name__ == "__main__":
    main()
