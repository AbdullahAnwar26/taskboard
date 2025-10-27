import random
import time
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class OTPManager:
    """
    Handles OTP generation, storage, and email sending.
    """

    _store = {}  # In-memory store for OTPs {email: {"otp": str, "timestamp": float}}

    @classmethod
    def generate_otp(cls, identifier: str) -> dict:
        """Generate a 6-digit OTP, store it temporarily, and send to email."""
        otp = str(random.randint(100000, 999999))
        cls._store[identifier] = {"otp": otp, "timestamp": time.time()}

        print(f"📧 OTP for {identifier}: {otp}")  # Log for debugging
        sent = cls._send_email(identifier, otp)

        if sent:
            message = f"✅ OTP has been sent to {identifier}. Please check your email inbox."
        else:
            message = "❌ Failed to send OTP. Please try again later."

        return {"success": sent, "message": message}

    @classmethod
    def _send_email(cls, recipient_email: str, otp: str) -> bool:
        """Send the generated OTP to the user's email using Gmail SMTP."""
        host = os.getenv("EMAIL_HOST", "smtp.gmail.com")
        port = int(os.getenv("EMAIL_PORT", 587))
        username = os.getenv("EMAIL_USERNAME")
        password = os.getenv("EMAIL_PASSWORD")
        sender_email = os.getenv("EMAIL_FROM", username)
        use_tls = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
        use_ssl = os.getenv("EMAIL_USE_SSL", "False").lower() == "true"

        if not all([host, port, username, password, sender_email]):
            print("⚠️ Missing email configuration in environment variables.")
            return False

        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Your TaskBoard OTP Code"
        msg["From"] = sender_email
        msg["To"] = recipient_email

        text = f"""
        Hello,

        Your One-Time Password (OTP) for TaskBoard is: {otp}

        This OTP is valid for 5 minutes.

        If you did not request this, please ignore this email.

        — TaskBoard Security Team
        """
        msg.attach(MIMEText(text.strip(), "plain"))

        try:
            if use_ssl:
                server = smtplib.SMTP_SSL(host, port)
            else:
                server = smtplib.SMTP(host, port)
                if use_tls:
                    server.starttls()

            server.login(username, password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
            server.quit()

            print(f"✅ OTP email successfully sent to {recipient_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send OTP email to {recipient_email}: {e}")
            return False

    @classmethod
    def verify_otp(cls, identifier: str, otp: str) -> bool:
        """Verify if the given OTP matches and is not expired."""
        record = cls._store.get(identifier)
        if not record:
            print(f"⚠️ No OTP record found for {identifier}")
            return False

        # Expired OTP check (5 minutes)
        if time.time() - record["timestamp"] > 300:
            del cls._store[identifier]
            print(f"⌛ OTP expired for {identifier}")
            return False

        # Match OTP
        if record["otp"] == otp:
            del cls._store[identifier]
            print(f"✅ OTP verified successfully for {identifier}")
            return True

        print(f"❌ Incorrect OTP entered for {identifier}")
        return False
