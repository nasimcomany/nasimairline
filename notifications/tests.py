from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from nasim.email_recipients import (
    HARD_BLOCKED_EMAILS,
    blocked_emails,
    merge_notification_emails,
    notification_emails_from_settings,
)
from notifications.tasks import send_email_task

KAMYAR = 'grifindorekamyar@gmail.com'


class BlockedRecipientTests(SimpleTestCase):
    def test_hard_block_applies_when_env_block_list_is_empty(self):
        with override_settings(BLOCKED_EMAILS=set()):
            self.assertIn(KAMYAR, blocked_emails())

    @override_settings(
        BLOCKED_EMAILS=set(),
        CHAT_NOTIFICATION_EMAILS=[KAMYAR, 'info@nasimair.com'],
        ALWAYS_NOTIFY_EMAILS=[KAMYAR, 'publicrelation@nasimair.com'],
    )
    def test_chat_settings_list_drops_hard_blocked(self):
        recipients = notification_emails_from_settings('CHAT_NOTIFICATION_EMAILS')
        self.assertEqual(recipients, ['info@nasimair.com'])
        self.assertNotIn(KAMYAR, recipients)

    @override_settings(
        BLOCKED_EMAILS=set(),
        ALWAYS_NOTIFY_EMAILS=[KAMYAR, 'info@nasimair.com'],
    )
    def test_merge_cannot_reintroduce_hard_blocked(self):
        recipients = merge_notification_emails([KAMYAR, 'publicrelation@nasimair.com'])
        self.assertNotIn(KAMYAR, {e.lower() for e in recipients})
        self.assertIn('info@nasimair.com', recipients)

    def test_hard_block_constant_contains_kamyar(self):
        self.assertIn(KAMYAR, HARD_BLOCKED_EMAILS)

    @override_settings(BLOCKED_EMAILS=set(), DEFAULT_FROM_EMAIL='noreply@nasimair.com')
    @patch('notifications.tasks.send_mail')
    def test_celery_task_strips_blocked_before_smtp(self, send_mail):
        send_mail.return_value = 1
        result = send_email_task.run(
            'chat',
            'body',
            [KAMYAR, 'info@nasimair.com'],
            'noreply@nasimair.com',
            True,
        )
        send_mail.assert_called_once()
        self.assertEqual(send_mail.call_args.kwargs['recipient_list'], ['info@nasimair.com'])
        self.assertEqual(result['to'], ['info@nasimair.com'])
        self.assertIn(KAMYAR, result['dropped'])
