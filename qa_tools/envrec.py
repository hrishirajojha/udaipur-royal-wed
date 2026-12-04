import asyncio, glob, json, os, shutil, subprocess, sys, time
from playwright.async_api import async_playwright

URL = os.environ.get("U", "http://localhost:3010/")
OUT = "/app/frontend/public/qa/envelope"
FF = open("/tmp/fw/ff").read().strip()
W, H = int(sys.argv[1]), int(sys.argv[2]); TAG = f"rec-{W}x{H}"
FRAMES = [0, 250, 500, 800, 1000, 1200, 1500, 1900, 2400, 3500]

async def main():
    d = f"/tmp/rec-{W}"; shutil.rmtree(d, ignore_errors=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        phone = W < 700
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2 if phone else 1, is_mobile=phone, has_touch=phone,
                                  record_video_dir=d, record_video_size={"width": W, "height": H})
        pg = await ctx.new_page(); t_start = time.time()
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(1500)
        t_tap = time.time() - t_start
        if phone: await pg.touchscreen.tap(W / 2, H / 2)
        else: await pg.mouse.click(W / 2, H / 2)
        await pg.wait_for_timeout(5500)
        await ctx.close(); await b.close()
    src = glob.glob(f"{d}/*.webm")[0]
    mp4 = f"{OUT}/{TAG}.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-movflags", "+faststart", mp4], check=True)
    # the recording starts with the page; find the tap by the first frame where the hint pill disappears is unreliable, so use wall clock
    for ms in FRAMES:
        t = t_tap + ms / 1000
        subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-q:v", "3", f"{OUT}/{TAG}-t{ms:04d}.jpg"], check=True)
    print(TAG, "tap at", round(t_tap, 3), "s of the recording")
asyncio.run(main())
