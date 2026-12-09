
from flask import Flask, render_template, request, send_file, jsonify
from yt_dlp import YoutubeDL
from pathlib import Path
from urllib.parse import urlparse
import uuid
import logging

# --------------------------------------------------
# APPLICATION SETUP
# --------------------------------------------------

BASE = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE / "templates"),
    static_folder=str(BASE / "static")
)

DOWNLOADS = BASE / "downloads"
DOWNLOADS.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO)

# --------------------------------------------------
# TIKTOK URL VALIDATION
# --------------------------------------------------

def valid_tiktok_url(url):
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()

        return (
            parsed.scheme in ("http", "https")
            and (
                host == "tiktok.com"
                or host.endswith(".tiktok.com")
            )
        )
    except Exception:
        return False


# --------------------------------------------------
# YT-DLP CONFIGURATION
# --------------------------------------------------


def get_ydl_options(**extra):
    options = {
        "quiet": False,
        "no_warnings": False,
        "verbose": True,
        "noplaylist": True,
        "socket_timeout": 20,
        "retries": 3,
        "extractor_retries": 2,
        "fragment_retries": 3,
        "impersonate": "chrome",
    }

    options.update(extra)
    return options



# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.get("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# VIDEO PREVIEW
# --------------------------------------------------

@app.post("/api/info")
def info():

    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()

    if not valid_tiktok_url(url):
        return jsonify(
            error="Please enter a valid TikTok video URL."
        ), 400

    try:
        opts = get_ydl_options(
            skip_download=True
        )

        with YoutubeDL(opts) as ydl:
            meta = ydl.extract_info(url, download=False)

        if not meta:
            return jsonify(
                error="TikTok did not return video information."
            ), 422

        return jsonify({
            "title": meta.get("title") or "TikTok video",
            "thumbnail": meta.get("thumbnail"),
            "duration": meta.get("duration"),
            "uploader": (
                meta.get("uploader")
                or meta.get("channel")
                or "TikTok creator"
            )
        })

    except Exception as exc:

        app.logger.exception("TikTok preview failed")

        return jsonify(
            error=(
                "Could not retrieve this video. "
                "It may be unavailable or restricted. "
                "Details: " + str(exc)[:400]
            )
        ), 422


# --------------------------------------------------
# VIDEO DOWNLOAD
# --------------------------------------------------

@app.post("/api/download")
def download():

    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()

    if not valid_tiktok_url(url):
        return jsonify(
            error="Please enter a valid TikTok video URL."
        ), 400

    job_id = uuid.uuid4().hex

    outtmpl = str(
        DOWNLOADS / f"{job_id}.%(ext)s"
    )

    opts = get_ydl_options(
        outtmpl=outtmpl,
        format="best[ext=mp4]/best",
        restrictfilenames=True,
        continuedl=True,
        concurrent_fragment_downloads=4,
    )

    try:

        with YoutubeDL(opts) as ydl:

            info_data = ydl.extract_info(
                url,
                download=True
            )

            filepath = Path(
                ydl.prepare_filename(info_data)
            )

            # Locate the downloaded file if its
            # extension differs from the expected one.

            if not filepath.exists():

                candidates = list(
                    DOWNLOADS.glob(job_id + ".*")
                )

                if candidates:
                    filepath = candidates[0]

            if not filepath.exists():
                return jsonify(
                    error="Download finished but the video file could not be located."
                ), 500

        return send_file(
            filepath,
            as_attachment=True,
            download_name=(
                f"TikSave-{job_id[:8]}{filepath.suffix}"
            )
        )

    except Exception as exc:

        app.logger.exception("TikTok download failed")

        return jsonify(
            error=(
                "Download failed. The video may be "
                "unavailable or restricted. Details: "
                + str(exc)[:400]
            )
        ), 422


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return jsonify(status="TikSave is running")


# --------------------------------------------------
# APPLICATION START
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
