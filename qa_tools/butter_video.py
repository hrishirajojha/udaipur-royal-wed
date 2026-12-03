import asyncio, glob, os, shutil, subprocess
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "http://localhost:3010")
OUT = "/app/frontend/public/qa/butter"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.goto(ROOT + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(2500)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        frames = []
        async def onf(e):
            frames.append((e["metadata"]["timestamp"], e["data"]))
            await cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
        cdp.on("Page.screencastFrame", lambda e: asyncio.ensure_future(onf(e)))
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 60, "maxWidth": 390, "maxHeight": 844, "everyNthFrame": 1})
        H = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        await cdp.send("Input.synthesizeScrollGesture", {"x": 200, "y": 600, "yDistance": -H, "speed": 1100, "gestureSourceType": "mouse"})
        await pg.wait_for_timeout(800)
        await cdp.send("Input.synthesizeScrollGesture", {"x": 200, "y": 300, "yDistance": H, "speed": 1600, "gestureSourceType": "mouse"})
        await pg.wait_for_timeout(800)
        await cdp.send("Page.stopScreencast"); await ctx.close(); await b.close()
    import base64
    d = "/tmp/vidf"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    t0 = frames[0][0]; n = 0; fps = 30
    for i, (t, data) in enumerate(frames):
        t1 = frames[i + 1][0] if i + 1 < len(frames) else t + 0.1
        for _ in range(max(1, round((t1 - t) * fps))):
            open(f"{d}/f{n:05d}.jpg", "wb").write(base64.b64decode(data)); n += 1
    print("frames", len(frames), "video frames", n)
    os.makedirs(OUT, exist_ok=True)
    subprocess.run([__import__("imageio_ffmpeg").get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "30", "-i", "/tmp/vidf/f%05d.jpg", "-vf", "scale=390:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "28", f"{OUT}/phone-scroll-4x.mp4"], check=True)
    print("video", os.path.getsize(f"{OUT}/phone-scroll-4x.mp4") // 1024, "KB")
asyncio.run(main())
