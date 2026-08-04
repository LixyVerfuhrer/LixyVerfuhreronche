from flask import Flask, request, render_template, redirect, url_for, send_from_directory, abort, session, flash
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import os
import uuid
import secrets
from functools import wraps

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Change this in production!

# ============== CONFIG ==============
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"mp4", "webm", "mov", "mkv", "avi", "m4v"}
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500 MB max

# Mot de passe pour uploader (change-le !)
# Génère un hash avec : python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('tonmotdepasse'))"
ADMIN_PASSWORD_HASH = generate_password_hash("Jet'aimeMukha!")  # ← CHANGE CE MOT DE PASSE

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if check_password_hash(ADMIN_PASSWORD_HASH, password):
            session["logged_in"] = True
            return redirect(url_for("upload"))
        flash("Mot de passe incorrect")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        if "video" not in request.files:
            flash("Aucun fichier sélectionné")
            return redirect(request.url)

        file = request.files["video"]
        if file.filename == "":
            flash("Aucun fichier sélectionné")
            return redirect(request.url)

        if file and allowed_file(file.filename):
            ext = file.filename.rsplit(".", 1)[1].lower()
            video_id = secrets.token_urlsafe(12)  # lien court et unique
            filename = f"{video_id}.{ext}"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            # Lien public
            public_url = url_for("watch", video_id=video_id, _external=True)
            return render_template("success.html", video_id=video_id, public_url=public_url)

        flash("Format non autorisé. Formats acceptés : " + ", ".join(ALLOWED_EXTENSIONS))
        return redirect(request.url)

    return render_template("upload.html")


@app.route("/v/<video_id>")
def watch(video_id):
    # Cherche le fichier qui commence par video_id
    for f in os.listdir(app.config["UPLOAD_FOLDER"]):
        if f.startswith(video_id + "."):
            return render_template("watch.html", video_id=video_id, filename=f)
    abort(404)


@app.route("/file/<filename>")
def serve_video(filename):
    # Sécurité basique : on ne sert que les fichiers du dossier uploads
    safe = secure_filename(filename)
    if safe != filename:
        abort(404)
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(413)
def too_large(e):
    flash("Fichier trop volumineux (max 500 Mo)")
    return redirect(url_for("upload"))


if __name__ == "__main__":
    # En production : utilise gunicorn ou un vrai serveur
    app.run(host="0.0.0.0", port=5000, debug=False)
