#!/usr/bin/env python3
"""Small web app: paste/upload a Chinese dialogue script and download generated MP3 audio."""

import asyncio
import tempfile
from pathlib import Path

from flask import Flask, render_template, request, send_file, flash, redirect, url_for

from tts_core import generate_to_file

app = Flask(__name__)
app.secret_key = "dev"  # only used for flash messages, not security-sensitive

MAX_CHARS = 5000


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    text = request.form.get("script", "").strip()

    upload = request.files.get("file")
    if upload and upload.filename:
        text = upload.read().decode("utf-8").strip()

    if not text:
        flash("Please paste a script or upload a text file.")
        return redirect(url_for("index"))

    if len(text) > MAX_CHARS:
        flash(f"Script too long ({len(text)} chars). Limit is {MAX_CHARS} characters.")
        return redirect(url_for("index"))

    male_first = request.form.get("voice_order") == "male"
    slow = request.form.get("speed") == "slow"

    with tempfile.TemporaryDirectory() as tmp:
        output_path = Path(tmp) / "output.mp3"
        try:
            asyncio.run(generate_to_file(text, output_path, male_first=male_first, slow=slow))
        except ValueError as e:
            flash(str(e))
            return redirect(url_for("index"))
        except Exception as e:
            flash(f"Audio generation failed: {e}")
            return redirect(url_for("index"))

        return send_file(
            output_path,
            mimetype="audio/mpeg",
            as_attachment=True,
            download_name="dialogue.mp3",
        )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
