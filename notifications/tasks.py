"""Email / notification Celery tasks — queue: notify"""
from __future__ import annotations

import logging

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from nasim.email_recipients import blocked_emails, drop_notification_emails

logger = logging.getLogger(__name__)


@shared_task(
    name='notifications.send_email',
    queue='notify',
    bind=True,
    max_retries=3,
    default_retry_delay=20,
    soft_time_limit=30,
    time_limit=45,
    acks_late=True,
    reject_on_worker_lost=True,
)

def send_email_task(
    self,
    subject: str,
    message: str,
    recipient_list: list,
    from_email: str | None = None,
    fail_silently: bool = False,
):
    try:
        original = list(recipient_list or [])
        filtered = drop_notification_emails(original, *blocked_emails())
        dropped = [e for e in original if e.strip().lower() not in {x.lower() for x in filtered}]
        if dropped:
            logger.warning(
                "EMAIL RECIPIENTS FILTERED: subject=%s dropped=%s kept=%s",
                subject,
                dropped,
                filtered,
            )
        if not filtered:
            logger.warning(
                "EMAIL NOT SENT: all recipients blocked. subject=%s original=%s",
                subject,
                original,
            )
            return {
                'sent': False,
                'count': 0,
                'to': [],
                'dropped': dropped,
            }

        sent_count = send_mail(
            subject=subject,
            message=message,
            from_email=(
                from_email
                or settings.DEFAULT_FROM_EMAIL
            ),
            recipient_list=filtered,
            fail_silently=fail_silently,
        )

        if sent_count == 0:
            raise RuntimeError(
                "Django send_mail returned 0; email was not sent."
            )

        logger.info(
            "EMAIL SENT: subject=%s recipients=%s count=%s",
            subject,
            filtered,
            sent_count,
        )

        return {
            'sent': True,
            'count': sent_count,
            'to': filtered,
            'dropped': dropped,
        }

    except Exception as exc:
        logger.exception("send_email_task failed")
        raise self.retry(exc=exc)