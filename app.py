
from flask import Flask, request, jsonify, render_template
from datetime import datetime
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "image" not in request.files:
        return jsonify({"error": "No image received"}), 400

    image = request.files["image"]

    filename = datetime.now().strftime("capture_%Y%m%d_%H%M%S_%f.png")

    image.save(os.path.join(UPLOAD_FOLDER, filename))

    return jsonify({
        "message": "Image uploaded successfully",
        "filename": filename
    })

if __name__ == "__main__":
    app.run(debug=True)
