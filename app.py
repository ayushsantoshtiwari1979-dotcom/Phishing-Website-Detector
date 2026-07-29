import os
from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename
from encryption import encrypt_file, decrypt_file

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create required folders if they don't exist
os.makedirs("uploads", exist_ok=True)
os.makedirs("encrypted", exist_ok=True)
os.makedirs("decrypted", exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


# -------------------- Encrypt --------------------

@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:
        return "No File Selected"

    file = request.files["file"]
    password = request.form["password"]

    if file.filename == "":
        return "Please Select a File"

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    # Save uploaded file
    file.save(filepath)

    # Encrypt file
    encrypted_file = encrypt_file(filepath, password)

    return render_template(
        "success.html",
        filename=filename,
        encrypted_name=os.path.basename(encrypted_file)
    )


# -------------------- Decrypt --------------------

@app.route("/decrypt", methods=["POST"])
def decrypt():

    if "file" not in request.files:
        return "No File Selected"

    file = request.files["file"]
    password = request.form["password"]

    if file.filename == "":
        return "Please Select a File"

    filename = secure_filename(file.filename)
    filepath = os.path.join("uploads", filename)

    file.save(filepath)

    decrypted_file = decrypt_file(filepath, password)

    return render_template(
        "decrypt_success.html",
        filename=os.path.basename(decrypted_file)
    )


# -------------------- Download Encrypted File --------------------

@app.route("/download/<filename>")
def download(filename):

    return send_from_directory(
        "encrypted",
        filename,
        as_attachment=True
    )


# -------------------- Download Decrypted File --------------------

@app.route("/download-decrypted/<filename>")
def download_decrypted(filename):

    return send_from_directory(
        "decrypted",
        filename,
        as_attachment=True
    )


# -------------------- Run Flask --------------------

if __name__ == "__main__":
    app.run(debug=True)