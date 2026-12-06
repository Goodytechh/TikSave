# TikSave — Local TikTok video downloader

TikSave is a small local web app. It does not require a domain, paid hosting, or a public server.

## Requirements
- A computer running Windows, macOS, or Linux
- Python 3.10 or newer
- Internet connection while retrieving TikTok videos

## Run it

1. Extract the ZIP file.
2. Open a terminal/command prompt in the `TikSave` folder.
3. Install dependencies:

   `python -m pip install -r requirements.txt`

4. Start the app:

   `python app.py`

5. Open this address in your browser:

   `http://127.0.0.1:5000`

Keep the terminal window open while using TikSave. Stop the app with Ctrl+C.

## Notes
- The server listens on `127.0.0.1`, so it is accessible only from the same computer by default.
- This is a local prototype, not a public hosted website.
- Video retrieval depends on TikTok access, video privacy, region restrictions, and changes to TikTok. On iPhone/iPad, the download opens the iOS share sheet when supported; choose “Save Video” to put it in Photos. iOS requires this confirmation.
- Download only videos you own or have permission to save. Respect creators' rights and TikTok's terms.
- TikSave is an independent project and is not affiliated with TikTok.
