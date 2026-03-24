import os
import io
import uuid
from reportlab.pdfgen import canvas
from flask import send_file
from werkzeug.utils import secure_filename
from flask import request
from ..models import ScholarshipApplication
from flask import current_app
from ..models import Drive
from flask import Blueprint, render_template, redirect, url_for, flash
from ..models import Donation, Volunteer, ContactMessage
from ..extensions import db
from ..models import GalleryImage
from ..models import Report
from ..models import BlogPost
from flask import send_from_directory
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email

main_bp = Blueprint("main", __name__)

# ---------------- FORMS ---------------- #

class DonationForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    amount = FloatField("Amount (INR)", validators=[DataRequired()])
    donation_type = SelectField("Donation Type",
                                 choices=[("one-time", "One-Time"),
                                          ("monthly", "Monthly")])
    submit = SubmitField("Donate")


class VolunteerForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[DataRequired()])
    message = TextAreaField("Why do you want to volunteer?")
    submit = SubmitField("Apply")


class ContactForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    message = TextAreaField("Message", validators=[DataRequired()])
    submit = SubmitField("Send Message")
class ScholarshipForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    income = StringField("Annual Family Income", validators=[DataRequired()])
    document = StringField("Upload PDF (Max 5MB)")  # handled manually
    submit = SubmitField("Apply")


# ---------------- ROUTES ---------------- #

@main_bp.route("/")
def index():
    total_donations = db.session.query(db.func.sum(Donation.amount)).scalar() or 0
    total_volunteers = Volunteer.query.count()
    return render_template("index.html",
                           total_donations=total_donations,
                           total_volunteers=total_volunteers)



@main_bp.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)
@main_bp.route("/donate", methods=["GET", "POST"])
def donate():
    form = DonationForm()
    if form.validate_on_submit():
        donation = Donation(
            name=form.name.data,
            email=form.email.data,
            amount=form.amount.data,
            donation_type=form.donation_type.data
        )
        db.session.add(donation)
        db.session.commit()
        flash("Thank you for your donation!", "success")
        return redirect(url_for("main.index"))
    return render_template("donate.html", form=form)


@main_bp.route("/volunteer", methods=["GET", "POST"])
def volunteer():
    form = VolunteerForm()
    if form.validate_on_submit():
        volunteer = Volunteer(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            message=form.message.data
        )
        db.session.add(volunteer)
        db.session.commit()
        flash("Volunteer application submitted!", "success")
        return redirect(url_for("main.index"))
    return render_template("volunteer.html", form=form)
@main_bp.route("/scholarship", methods=["GET", "POST"])
def scholarship():
    form = ScholarshipForm()

    if form.validate_on_submit():

        file = request.files.get("document")

        if not file or file.filename == "":
            flash("PDF document is required.", "danger")
            return redirect(url_for("main.scholarship"))

        if not file.filename.lower().endswith(".pdf"):
            flash("Only PDF files allowed.", "danger")
            return redirect(url_for("main.scholarship"))

        
        unique_name = str(uuid.uuid4()) + ".pdf"
        filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        file.save(filepath)

        application = ScholarshipApplication(
            name=form.name.data,
            email=form.email.data,
            income=form.income.data,
            document_filename=unique_name
        )

        db.session.add(application)
        db.session.commit()

        flash("Scholarship application submitted successfully!", "success")
        return redirect(url_for("main.index"))

    return render_template("scholarship.html", form=form)


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        message = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            message=form.message.data
        )
        db.session.add(message)
        db.session.commit()
        flash("Message sent successfully!", "success")
        return redirect(url_for("main.index"))
    return render_template("contact.html", form=form)


@main_bp.route("/blog")
def blog():
    posts = BlogPost.query.order_by(BlogPost.timestamp.desc()).all()
    return render_template("blog.html", posts=posts)

@main_bp.route("/blog/<int:post_id>")
def blog_detail(post_id):
    post = BlogPost.query.get_or_404(post_id)
    return render_template("blog_detail.html", post=post)



@main_bp.route("/drives")
def drives():
    past = Drive.query.filter_by(drive_type="past").all()
    upcoming = Drive.query.filter_by(drive_type="upcoming").all()
    return render_template("drives.html", past=past, upcoming=upcoming)
@main_bp.route("/gallery")
def gallery():
    images = GalleryImage.query.all()
    return render_template("gallery.html", images=images)
@main_bp.route("/transparency")
def transparency():
    reports = Report.query.all()
    return render_template("transparency.html", reports=reports)


@main_bp.route("/receipt/<int:donation_id>")
def generate_receipt(donation_id):
    donation = Donation.query.get_or_404(donation_id)

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer)
    p.drawString(100, 800, "Madad Kar Foundation")
    p.drawString(100, 780, f"Donor: {donation.name}")
    p.drawString(100, 760, f"Amount: ₹{donation.amount}")
    p.drawString(100, 740, f"Type: {donation.donation_type}")
    p.save()

    buffer.seek(0)
    return send_file(buffer, as_attachment=True,
                     download_name="receipt.pdf",
                     mimetype="application/pdf")