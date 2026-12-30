import asyncio
import base64
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from io import BytesIO

import websockets
from PIL import Image
from winrt.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as MediaManager,
    GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus,
)
from winrt.windows.storage.streams import DataReader

HOST = "127.0.0.1"
PORT = 8765

clients = set()
cached_track = ""
cached_cover = ""


def find_hd_cover(title, artist):
    params = urllib.parse.urlencode({"term": f"{artist} {title}", "entity": "song", "limit": 1})
    req = urllib.request.Request(
        f"https://itunes.apple.com/search?{params}",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode())
            hits = data.get("results", [])
            if hits and hits[0].get("artworkUrl100"):
                return hits[0]["artworkUrl100"].replace("100x100bb", "1000x1000bb")
    except Exception:
        return ""
    return ""


async def crop_fallback_cover(thumb):
    if not thumb:
        return ""
    try:
        stream = await thumb.open_read_async()
        if not stream.size:
            return ""
        reader = DataReader(stream)
        await reader.load_async(stream.size)
        raw = bytearray(stream.size)
        reader.read_bytes(raw)
        reader.close()

        img = Image.open(BytesIO(raw)).convert("RGB")
        w, h = img.size
        img = img.crop((int(w * 0.1), 0, int(w * 0.9), int(h * 0.78)))

        buf = BytesIO()
        img.save(buf, format="JPEG", quality=92)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return ""


async def get_now_playing(mgr):
    global cached_track, cached_cover

    target = None
    for s in mgr.get_sessions():
        if "spotify" in (s.source_app_user_model_id or "").lower():
            target = s
            break
    if not target:
        target = mgr.get_current_session()
    if not target:
        return None

    props = await target.try_get_media_properties_async()
    if not props.title:
        return None

    pb = target.get_playback_info()
    tl = target.get_timeline_properties()

    playing = pb.playback_status == PlaybackStatus.PLAYING
    dur = tl.end_time.total_seconds() if tl.end_time else 0
    pos = tl.position.total_seconds() if tl.position else 0

    if playing and tl.last_updated_time:
        delta = (datetime.now(timezone.utc) - tl.last_updated_time.astimezone(timezone.utc)).total_seconds()
        if 0 < delta < 600:
            pos += delta

    key = f"{props.title} - {props.artist}"
    if key != cached_track:
        hd = await asyncio.to_thread(find_hd_cover, props.title, props.artist)
        cached_cover = hd if hd else await crop_fallback_cover(props.thumbnail)
        cached_track = key

    return {
        "title": props.title,
        "artist": props.artist or "",
        "album": props.album_title or "",
        "cover": cached_cover,
        "isPlaying": playing,
        "duration": max(dur, 0),
        "position": max(pos, 0),
    }


async def poll_loop():
    mgr = await MediaManager.request_async()
    while True:
        if clients:
            try:
                info = await get_now_playing(mgr)
                if info:
                    websockets.broadcast(clients, json.dumps(info))
            except Exception as e:
                print(f"error: {e}")
        await asyncio.sleep(0.1)


async def on_client(ws):
    clients.add(ws)
    print(f"client connected ({len(clients)})")
    try:
        async for _ in ws:
            pass
    finally:
        clients.discard(ws)
        print(f"client disconnected ({len(clients)})")


async def run():
    print(f"listening on ws://{HOST}:{PORT}")
    async with websockets.serve(on_client, HOST, PORT):
        await poll_loop()


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass