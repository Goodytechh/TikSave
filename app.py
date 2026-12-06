from flask import Flask, render_template, request, send_file, jsonify
from yt_dlp import YoutubeDL
from pathlib import Path
import uuid
import os
import threading
BASE = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE / "templates"),
    static_folder=str(BASE / "static")
)

DOWNLOADS = BASE / "downloads"
DOWNLOADS.mkdir(exist_ok=True)

# Temporary files are named uniquely to avoid collisions between downloads.
jobs = {}
lock = threading.Lock()

def valid_tiktok_url(url: str) -> bool:
    from urllib.parse import urlparse
    try:
        host = (urlparse(url).hostname or "").lower()
        return host == "tiktok.com" or host.endswith(".tiktok.com")
    except Exception:
        return False

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/info")
def info():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not valid_tiktok_url(url):
        return jsonify(error="Please enter a valid TikTok video URL."), 400
    try:
        opts = {"quiet": True, "no_warnings": True, "skip_download": True}
        with YoutubeDL(opts) as ydl:
            meta = ydl.extract_info(url, download=False)
        return jsonify({
            "title": meta.get("title") or "TikTok video",
            "thumbnail": meta.get("thumbnail"),
            "duration": meta.get("duration"),
            "uploader": meta.get("uploader") or meta.get("channel") or "TikTok creator"
        })
    except Exception as exc:
        return jsonify(error="Could not retrieve this video. It may be private, unavailable, or restricted. Details: " + str(exc)[:240]), 422

@app.post("/api/download")
def download():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not valid_tiktok_url(url):
        return jsonify(error="Please enter a valid TikTok video URL."), 400

    job_id = uuid.uuid4().hex
    outtmpl = str(DOWNLOADS / f"{job_id}.%(ext)s")
    opts = {
        "quiet": True,
        "no_warnings": True,
        "outtmpl": outtmpl,
        # Prefer a ready-to-download MP4 to avoid unnecessary merging.
        # Fall back to the best available stream when MP4 is unavailable.
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
        "restrictfilenames": True,
        "retries": 3,
        "fragment_retries": 3,
        "concurrent_fragment_downloads": 8,
        "socket_timeout": 15,
        "continuedl": True,
    }
    try:
        with YoutubeDL(opts) as ydl:
            info_data = ydl.extract_info(url, download=True)
            filepath = Path(ydl.prepare_filename(info_data))
            if not filepath.exists():
                candidates = list(DOWNLOADS.glob(job_id + ".*"))
                if candidates:
                    filepath = candidates[0]
            if not filepath.exists():
                return jsonify(error="The download completed but the file could not be located."), 500
        return send_file(filepath, as_attachment=True, download_name=f"TikSave-{job_id[:8]}{filepath.suffix}")
    except Exception as exc:
        return jsonify(error="Download failed. The video may be private, restricted, or unavailable. Details: " + str(exc)[:240]), 422

if __name__ == "__main__":
    # Local-only by default: not exposed to the public internet.
    app.run(host="127.0.0.1", port=5000, debug=False)
