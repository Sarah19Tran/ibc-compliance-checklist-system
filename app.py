from flask import Flask, render_template, request
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
import smtplib
from email.message import EmailMessage
import os

app = Flask(__name__)

EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")

@app.route("/")
def form():
    return render_template("form.html")

@app.route("/submit", methods=["POST"])
def submit():
    data = request.form
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"IBC_Check_{timestamp}.pdf"

    generate_pdf(data, filename)
    send_email(filename)

    return "Submission successful. PDF emailed."

def generate_pdf(data, filename):
    c = canvas.Canvas(filename, pagesize=A4)
    y = 800

    c.drawString(50, y, "IBC Compliance Checklist")
    y -= 30

    for key in data:
        c.drawString(50, y, f"{key}: {data[key]}")
        y -= 20

    c.save()

def send_email(filename):
    msg = EmailMessage()
    msg["Subject"] = "IBC Compliance Submission"
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = "info@sigmatelford.com.au"
    msg.set_content("Attached is the completed IBC checklist.")

    with open(filename, "rb") as f:
        file_data = f.read()

    msg.add_attachment(file_data,
                       maintype="application",
                       subtype="pdf",
                       filename=filename)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(msg)

if __name__ == "__main__":
    app.run()
