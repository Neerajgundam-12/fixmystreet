from flask import Flask, request, jsonify, send_from_directory
from email.message import EmailMessage
import smtplib
import os

app = Flask(__name__, static_folder='.', static_url_path='')

# ---------- Email configuration ----------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "rohithmanche@gmail.com"      # change
SENDER_PASSWORD = "thtmqxokbdomumdo"             # change (Gmail app password)
TARGET_EMAIL = "bunnymanche@gmail.com"           # change

# ---------- Routes ----------

@app.route("/")
def index():
    # serves index.html from current folder
    return app.send_static_file("index.html")


@app.route("/send_report", methods=["POST"])
@app.route("/api/send_email", methods=["POST"])
def send_report():
    try:
        description = request.form.get("desc", "")
        if not description:
            description = request.form.get("description", "")

        location_text = request.form.get("locationText", "")
        if not location_text:
            location_text = request.form.get("location", "")

        subject = request.form.get("subject", "New FixMyStreet report")
        recipient = request.form.get("to", TARGET_EMAIL) or TARGET_EMAIL
        maps_link = request.form.get("mapsLink", "")
        image = request.files.get("image")

        if not description or not location_text:
            return jsonify({"success": False, "error": "Missing required fields"}), 400

        body = f"New FixMyStreet report\n"
        body += f"Location:\n  {location_text}\n"
        if maps_link:
            body += f"Maps link: {maps_link}\n"
        body += f"\nDescription:\n{description}\n"

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient
        msg.set_content(body)

        if image and image.filename:
            img_data = image.read()
            filename = image.filename
            subtype = "jpeg"
            if filename.lower().endswith(".png"):
                subtype = "png"
            elif filename.lower().endswith(".jpg") or filename.lower().endswith(".jpeg"):
                subtype = "jpeg"
            msg.add_attachment(
                img_data,
                maintype="image",
                subtype=subtype,
                filename=filename,
            )

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp.send_message(msg)

        return jsonify({"success": True, "message": "Email sent"}), 200

    except Exception as e:
        print("Error sending report:", e)
        return jsonify({"success": False, "error": str(e)}), 500


# serve other static files such as CSS, images, JS if needed
@app.route("/<path:filename>")
def base_static(filename):
    return send_from_directory(".", filename)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)