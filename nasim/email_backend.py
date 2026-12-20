
import logging
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.smtp import EmailBackend as SMTPEmailBackend
from django.core.mail.backends.console import EmailBackend as ConsoleEmailBackend

logger = logging.getLogger(__name__)


class BlockedRecipientsMixin:
    def send_messages(self, email_messages):
        import os

        blocked = {
            email.strip().lower()
            for email in getattr(settings, 'BLOCKED_EMAILS', [])
            if email and email.strip()
        }

        allowed_messages = []

        for message in email_messages:
            removed = []

            for field in ('to', 'cc', 'bcc'):
                addresses = getattr(message, field, None) or []
                allowed = []

                for address in addresses:
                    normalized = parseaddr(str(address))[1].strip().lower()

                    if normalized in blocked:
                        removed.append(normalized)
                    else:
                        allowed.append(address)

                setattr(message, field, allowed)

            logger.warning(
                "EMAIL_BACKEND_CHECK pid=%s subject=%s blocked=%s removed=%s",
                os.getpid(),
                message.subject,
                blocked,
                removed,
            )

            if message.recipients():
                allowed_messages.append(message)
            else:
                logger.warning(
                    "EMAIL_NOT_SENT: all recipients blocked. Subject=%s",
                    message.subject,
                )

        return super().send_messages(allowed_messages)


class EmailBackend(BlockedRecipientsMixin, SMTPEmailBackend):
    pass


class ConsoleEmailBackend(BlockedRecipientsMixin, ConsoleEmailBackend):
    pass