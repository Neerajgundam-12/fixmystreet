from flask import Flask, jsonify, request, send_from_directory
from email.message import EmailMessage
from dotenv import load_dotenv
import smtplib
import requests
import os

# Load environment variables from .env
load_dotenv()

app = Flask(__name__, static_url_path="", static_folder=".")

# ============================================================
# CONFIGURATION
# ============================================================

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
TARGET_EMAIL = os.getenv("TARGET_EMAIL")


# ============================================================
# CHECK CONFIGURATION
# ============================================================

print("\n========================================")
print("FixMyStreet Backend")
print("========================================")

if not SENDER_EMAIL:
    print("ERROR: SENDER_EMAIL is missing in .env")

if not SENDER_PASSWORD:
    print("ERROR: SENDER_PASSWORD is missing in .env")

if not TARGET_EMAIL:
    print("ERROR: TARGET_EMAIL is missing in .env")

if SENDER_EMAIL:
    print("Sender :", SENDER_EMAIL)

if TARGET_EMAIL:
    print("Target :", TARGET_EMAIL)

print("========================================\n")


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "message": "FixMyStreet backend is running"
    })


# ============================================================
# GET LOCATION
# ============================================================

@app.route("/get_location", methods=["GET"])
def get_location():

    try:
        ip = request.remote_addr

        # When running locally, remote_addr may be 127.0.0.1.
        # ipapi may not give useful location information for that.
        response = requests.get(
            f"https://ipapi.co/{ip}/json/",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return jsonify({
            "success": True,
            "ip": ip,
            "city": data.get("city"),
            "region": data.get("region"),
            "country": data.get("country_name"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude")
        })

    except Exception as e:

        print("\nLOCATION ERROR:")
        print(repr(e))

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ============================================================
# SEND EMAIL
# ============================================================

@app.route("/api/send_email", methods=["POST"])
def send_email():

    print("\n========================================")
    print("NEW REPORT RECEIVED")
    print("========================================")

    try:

        # ------------------------------------------------------
        # Check email configuration
        # ------------------------------------------------------

        if not SENDER_EMAIL:
            print("ERROR: SENDER_EMAIL is not configured")

            return jsonify({
                "success": False,
                "error": "SENDER_EMAIL is not configured"
            }), 500

        if not SENDER_PASSWORD:
            print("ERROR: SENDER_PASSWORD is not configured")

            return jsonify({
                "success": False,
                "error": "SENDER_PASSWORD is not configured"
            }), 500

        if not TARGET_EMAIL:
            print("ERROR: TARGET_EMAIL is not configured")

            return jsonify({
                "success": False,
                "error": "TARGET_EMAIL is not configured"
            }), 500


        # ------------------------------------------------------
        # Get form data
        # ------------------------------------------------------

        description = (
            request.form.get("desc")
            or request.form.get("description")
            or ""
        ).strip()

        location_text = (
            request.form.get("locationText")
            or request.form.get("location")
            or ""
        ).strip()

        maps_link = (
            request.form.get("mapsLink")
            or ""
        ).strip()

        image = request.files.get("image")


        print("Description :", description)
        print("Location    :", location_text)
        print("Maps Link   :", maps_link)

        if image:
            print("Image       :", image.filename)
        else:
            print("Image       : No image")


        # ------------------------------------------------------
        # Validate required fields
        # ------------------------------------------------------

        if not description:

            print("ERROR: Description is missing")

            return jsonify({
                "success": False,
                "error": "Description is required"
            }), 400


        if not location_text:

            print("ERROR: Location is missing")

            return jsonify({
                "success": False,
                "error": "Location is required"
            }), 400


        # ------------------------------------------------------
        # Create email body
        # ------------------------------------------------------

        body = f"""
New FixMyStreet Report

Location:
{location_text}
"""

        if maps_link:
            body += f"""
Google Maps:
{maps_link}
"""

        body += f"""
Description:
{description}

--------------------------------
FixMyStreet
"""

        # ------------------------------------------------------
        # Create email
        # ------------------------------------------------------

        msg = EmailMessage()

        msg["Subject"] = "New FixMyStreet Report"
        msg["From"] = SENDER_EMAIL

        # IMPORTANT:
        # Always send to the fixed target email.
        # Do NOT take the recipient from the browser.
        msg["To"] = TARGET_EMAIL

        msg.set_content(body)


        # ------------------------------------------------------
        # Attach image if provided
        # ------------------------------------------------------

        if image and image.filename:

            filename = image.filename

            img_data = image.read()

            lower_filename = filename.lower()

            if lower_filename.endswith(".png"):

                maintype = "image"
                subtype = "png"

            elif (
                lower_filename.endswith(".jpg")
                or lower_filename.endswith(".jpeg")
            ):

                maintype = "image"
                subtype = "jpeg"

            elif lower_filename.endswith(".gif"):

                maintype = "image"
                subtype = "gif"

            else:

                maintype = "application"
                subtype = "octet-stream"


            msg.add_attachment(
                img_data,
                maintype=maintype,
                subtype=subtype,
                filename=filename
            )

            print("Attachment added:", filename)


        # ------------------------------------------------------
        # Connect to Gmail SMTP
        # ------------------------------------------------------

        print("\nConnecting to Gmail SMTP...")

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=30
        ) as smtp:

            print("Connected to Gmail SMTP")

            # Enable TLS
            smtp.ehlo()

            print("Starting TLS...")

            smtp.starttls()

            smtp.ehlo()

            print("TLS connection established")

            # --------------------------------------------------
            # Login
            # --------------------------------------------------

            print("Logging into Gmail...")
            print("Login email:", SENDER_EMAIL)

            smtp.login(
                SENDER_EMAIL,
                SENDER_PASSWORD
            )

            print("Gmail authentication successful")

            # --------------------------------------------------
            # Send email
            # --------------------------------------------------

            print("Sending email...")
            print("Recipient:", TARGET_EMAIL)

            smtp.send_message(msg)

            print("EMAIL SENT SUCCESSFULLY")


        # ------------------------------------------------------
        # Success response
        # ------------------------------------------------------

        print("========================================")
        print("REPORT SENT SUCCESSFULLY")
        print("========================================\n")

        return jsonify({
            "success": True,
            "message": "Report sent successfully"
        }), 200


    # ========================================================
    # SMTP ERROR
    # ========================================================

    except smtplib.SMTPAuthenticationError as e:

        print("\n========================================")
        print("GMAIL AUTHENTICATION ERROR")
        print("========================================")
        print(repr(e))
        print("========================================\n")

        return jsonify({
            "success": False,
            "error": "Gmail authentication failed. Check your email and App Password.",
            "details": str(e)
        }), 500


    except smtplib.SMTPException as e:

        print("\n========================================")
        print("SMTP ERROR")
        print("========================================")
        print(repr(e))
        print("========================================\n")

        return jsonify({
            "success": False,
            "error": "SMTP error occurred while sending email.",
            "details": str(e)
        }), 500


    # ========================================================
    # GENERAL ERROR
    # ========================================================

    except Exception as e:

        print("\n========================================")
        print("GENERAL EMAIL ERROR")
        print("========================================")
        print(type(e).__name__)
        print(repr(e))
        print("========================================\n")

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ============================================================
# SERVE FRONTEND
# ============================================================

@app.route("/")
def serve_index():

    return send_from_directory(
        ".",
        "index.html"
    )


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    print("Starting Flask server...")
    print("URL: http://localhost:5000")
    print("Health: http://localhost:5000/api/health")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )