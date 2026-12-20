
from flask import Flask, request, jsonify, render_template
from datetime import datetime
import os
import requests

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "image" not in request.files:
        return jsonify({"error": "No image received"}), 400

    image = request.files["image"]

    if not image.filename:
        return jsonify({"error": "Invalid image"}), 400

    if image.mimetype not in ["image/png", "image/jpeg", "image/webp"]:
        return jsonify({"error": "Unsupported image format"}), 400

    private_key = os.environ.get("IMAGEKIT_PRIVATE_KEY")

    if not private_key:
        return jsonify({"error": "ImageKit key is missing"}), 500

    filename = datetime.now().strftime(
        "capture_%Y%m%d_%H%M%S_%f.png"
    )

    try:
        response = requests.post(
            "https://upload.imagekit.io/api/v1/files/upload",
            files={
                "file": (
                    filename,
                    image.stream,
                    image.mimetype
                )
            },
            data={
                "fileName": filename,
                "useUniqueFileName": "true"
            },
            auth=(private_key, ""),
            timeout=30
        )

        if response.status_code != 200:
            return jsonify({
                "error": "ImageKit upload failed",
                "details": response.text[:500]
            }), 502

        result = response.json()

        return jsonify({
            "success": True,
            "message": "Image uploaded successfully",
            "filename": result.get("name"),
            "url": result.get("url"),
            "fileId": result.get("fileId")
        })

    except requests.RequestException:
        return jsonify({
            "error": "Connection to ImageKit failed"
        }), 502

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Image exceeds 5MB limit"}), 413

if __name__ == "__main__":
    app.run(debug=False)