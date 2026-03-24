from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from ..extensions import db
from ..models import (Donation, Volunteer, ScholarshipApplication,
                      BlogPost, Drive, GalleryImage, Report)
import os, uuid
from flask import current_app
from werkzeug.utils import secure_filename

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@login_required
def dashboard():
    page = request.args.get("page", 1, type=int)
    donations     = Donation.query.paginate(page=page, per_page=10)
    volunteers    = Volunteer.query.paginate(page=page, per_page=10)
    applications  = ScholarshipApplication.query.paginate(page=page, per_page=10)
    drives        = Drive.query.order_by(Drive.id.desc()).all()
    gallery       = GalleryImage.query.all()
    reports       = Report.query.all()
    return render_template("admin_dashboard.html",
                           donations=donations,
                           volunteers=volunteers,
                           applications=applications,
                           drives=drives,
                           gallery=gallery,
                           reports=reports)


# ── Blog ────────────────────────────────────────────────
@admin_bp.route("/add_blog", methods=["GET", "POST"])
@login_required
def add_blog():
    if request.method == "POST":
        title   = request.form.get("title")
        content = request.form.get("content")
        if not title or not content:
            flash("All fields required", "danger")
            return redirect(url_for("admin.add_blog"))
        db.session.add(BlogPost(title=title, content=content))
        db.session.commit()
        flash("Blog post published!", "success")
        return redirect(url_for("admin.dashboard"))
    return render_template("add_blog.html")


# ── Drive ───────────────────────────────────────────────
@admin_bp.route("/add_drive", methods=["GET", "POST"])
@login_required
def add_drive():
    if request.method == "POST":
        drive = Drive(
            title       = request.form.get("title"),
            description = request.form.get("description"),
            drive_type  = request.form.get("drive_type"),
            date        = request.form.get("date")
        )
        db.session.add(drive)
        db.session.commit()
        flash("Drive added successfully!", "success")
        return redirect(url_for("admin.dashboard"))
    return render_template("add_drive.html")


# ── Gallery ─────────────────────────────────────────────
@admin_bp.route("/upload_gallery", methods=["POST"])
@login_required
def upload_gallery():
    file = request.files.get("image")
    if not file or file.filename == "":
        flash("No image selected.", "danger")
        return redirect(url_for("admin.dashboard"))
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
        flash("Only image files allowed (jpg, png, webp, gif).", "danger")
        return redirect(url_for("admin.dashboard"))
    filename = str(uuid.uuid4()) + ext
    file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
    db.session.add(GalleryImage(filename=filename))
    db.session.commit()
    flash("Image uploaded to gallery!", "success")
    return redirect(url_for("admin.dashboard"))


# ── Transparency Report ──────────────────────────────────
@admin_bp.route("/upload_report", methods=["POST"])
@login_required
def upload_report():
    title = request.form.get("title")
    file  = request.files.get("report")
    if not title or not file or file.filename == "":
        flash("Title and PDF file are required.", "danger")
        return redirect(url_for("admin.dashboard"))
    if not file.filename.lower().endswith(".pdf"):
        flash("Only PDF files allowed.", "danger")
        return redirect(url_for("admin.dashboard"))
    filename = str(uuid.uuid4()) + ".pdf"
    file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
    db.session.add(Report(title=title, filename=filename))
    db.session.commit()
    flash("Report uploaded successfully!", "success")
    return redirect(url_for("admin.dashboard"))


# ── Search Donations ─────────────────────────────────────
@admin_bp.route("/search_donations")
@login_required
def search_donations():
    keyword = request.args.get("q", "")
    results = Donation.query.filter(Donation.name.contains(keyword)).all()
    return render_template("search_results.html", results=results)