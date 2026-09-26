"""
Email sending service using SMTP.
"""

import logging
import smtplib
from email.message import EmailMessage
from typing import Optional

from config import (
    SMTP_HOST,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_PASSWORD,
    SMTP_FROM_EMAIL,
)

logger = logging.getLogger(__name__)


class EmailService:
    """
    Handles sending emails through an SMTP server.
    """

    def __init__(
        self,
        host: str = SMTP_HOST,
        port: int = SMTP_PORT,
        username: str = SMTP_USERNAME,
        password: str = SMTP_PASSWORD,
        from_email: str = SMTP_FROM_EMAIL,
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.from_email = from_email or username

        if not self.host:
            raise ValueError("SMTP_HOST is not configured.")

        if not self.username:
            raise ValueError("SMTP_USERNAME is not configured.")

        if not self.password:
            raise ValueError("SMTP_PASSWORD is not configured.")

        if not self.from_email:
            raise ValueError("SMTP_FROM_EMAIL is not configured.")

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        reply_to: Optional[str] = None,
    ) -> dict:
        """
        Send a plain-text email through SMTP.
        """

        if not to_email:
            return {
                "status": "failed",
                "error": "Recipient email is required.",
            }

        if not subject:
            return {
                "status": "failed",
                "error": "Email subject is required.",
            }

        if not body:
            return {
                "status": "failed",
                "error": "Email body is required.",
            }

        try:
            message = EmailMessage()

            message["From"] = self.from_email
            message["To"] = to_email
            message["Subject"] = subject

            if reply_to:
                message["Reply-To"] = reply_to

            message.set_content(body)

            with smtplib.SMTP(
                self.host,
                self.port,
                timeout=30,
            ) as server:

                server.ehlo()
                server.starttls()
                server.ehlo()

                server.login(
                    self.username,
                    self.password,
                )

                server.send_message(message)

            logger.info(
                "Email successfully sent to %s",
                to_email,
            )

            return {
                "status": "success",
                "message": "Email sent successfully.",
                "to_email": to_email,
                "subject": subject,
            }

        except smtplib.SMTPAuthenticationError:

            logger.exception(
                "SMTP authentication failed."
            )

            return {
                "status": "failed",
                "error": (
                    "SMTP authentication failed. "
                    "Check SMTP username/password."
                ),
            }

        except smtplib.SMTPException as exc:

            logger.exception(
                "SMTP error while sending email."
            )

            return {
                "status": "failed",
                "error": f"SMTP error: {str(exc)}",
            }

        except Exception as exc:

            logger.exception(
                "Unexpected error while sending email."
            )

            return {
                "status": "failed",
                "error": str(exc),
            }