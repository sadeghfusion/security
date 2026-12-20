from flask import Flask, request, jsonify, render_template
from datetime import datetime
import os
import requests

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

IMAGEKIT_URL = "https://upload.imagekit.io/api/v1/files/upload"

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    @app.route("/upload", methods=["POST"])
    def upload():
        print("UPLOAD ROUTE REACHED", flush=True)

    if "image" not in request.files:
        return jsonify({"success": False, "error": "No image received"}), 400

    image = request.files["image"]

    if not image.filename:
        return jsonify({"success": False, "error": "Invalid filename"}), 400

    allowed_types = {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp"
    }

    if image.mimetype not in allowed_types:
        return jsonify({"success": False, "error": "Unsupported image format"}), 415

    private_key = os.environ.get("IMAGEKIT_PRIVATE_KEY")

    if not private_key:
        app.logger.error("IMAGEKIT_PRIVATE_KEY is missing")
        return jsonify({"success": False, "error": "Server configuration error"}), 500

    filename = datetime.now().strftime(
        f"capture_%Y%m%d_%H%M%S_%f.{allowed_types[image.mimetype]}"
    )

    try:
        response = requests.post(
            IMAGEKIT_URL,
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
            timeout=(10, 40)
        )

        if not response.ok:
            app.logger.error(
                "ImageKit error: %s %s",
                response.status_code,
                response.text[:500]
            )
            return jsonify({
                "success": False,
                "error": "ImageKit upload failed"
            }), 502

        result = response.json()

        return jsonify({
            "success": True,
            "message": "Image uploaded successfully",
            "filename": result.get("name"),
            "url": result.get("url"),
            "fileId": result.get("fileId")
        }), 200

    except requests.Timeout:
        app.logger.exception("ImageKit timeout")
        return jsonify({
            "success": False,
            "error": "ImageKit request timed out"
        }), 504

    except requests.RequestException:
        app.logger.exception("ImageKit connection error")
        return jsonify({
            "success": False,
            "error": "Could not connect to ImageKit"
        }), 502

    except ValueError:
        app.logger.exception("Invalid ImageKit response")
        return jsonify({
            "success": False,
            "error": "Invalid response from ImageKit"
        }), 502


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "error": "Image exceeds 5MB limit"
    }), 413


if __name__ == "__main__":
    app.run(debug=False)