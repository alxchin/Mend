import logging

import resend

from app.config import settings

logger = logging.getLogger(__name__)


def send_email(to: str, subject: str, html: str) -> None:
    """Low-level send, isolated so tests can monkeypatch it instead of
    hitting the real Resend API (and so a missing/invalid API key degrades
    to a logged failure instead of crashing the request that triggered it --
    losing a confirmation email shouldn't break signup)."""
    if not settings.resend_api_key:
        logger.warning("RESEND_API_KEY not configured -- skipping email to %s: %s", to, subject)
        return
    resend.api_key = settings.resend_api_key
    try:
        resend.Emails.send({"from": settings.email_from, "to": [to], "subject": subject, "html": html})
    except Exception:
        logger.exception("Failed to send email to %s", to)


def send_verification_email(to: str, raw_token: str) -> None:
    link = f"{settings.frontend_url}/?verify_token={raw_token}"
    send_email(
        to,
        "Verify your Mend account",
        f'<p>Confirm your email to finish setting up your Mend account.</p>'
        f'<p><a href="{link}">Verify email address</a></p>'
        f"<p>This link expires in 24 hours. If you didn't create an account, you can ignore this email.</p>",
    )


def send_password_reset_email(to: str, raw_token: str) -> None:
    link = f"{settings.frontend_url}/?reset_token={raw_token}"
    send_email(
        to,
        "Reset your Mend password",
        f"<p>Someone requested a password reset for this account.</p>"
        f'<p><a href="{link}">Reset your password</a></p>'
        f"<p>This link expires in 1 hour. If you didn't request this, you can ignore this email.</p>",
    )


def send_account_already_exists_email(to: str) -> None:
    send_email(
        to,
        "Someone tried to sign up with your email",
        "<p>Someone just tried to create a Mend account using this email address, "
        "but you already have one.</p>"
        "<p>If this was you, just log in instead. If you forgot your password, "
        "use the \"Forgot password\" link on the sign-in form.</p>"
        "<p>If this wasn't you, you can safely ignore this email.</p>",
    )
