"""
Safe task dispatch: uses Celery when broker is up; otherwise runs inline.
Never lets a notification failure break the HTTP response.
"""
from __future__ import annotations

import logging
from typing import Any, Optional

from django.conf import settings

logger = logging.getLogger(__name__)

def enqueue(
    task,
    *args,
    countdown: Optional[int] = None,
    allow_inline: bool = True,
    **kwargs,
) -> Any:
    """
    Enqueue a Celery task or optionally run it synchronously as fallback.
    Supports explicit queue routing.
    """
    eager = getattr(settings, 'CELERY_TASK_ALWAYS_EAGER', False)

    if eager:
        if not allow_inline:
            logger.debug(
                'Skipping eager inline for %s (allow_inline=False)',
                getattr(task, 'name', task),
            )
            return None

        kwargs.pop('queue', None)
        return task.apply(args=args, kwargs=kwargs)

    kwargs.pop('allow_inline', None)
    queue = kwargs.pop('queue', None)

    try:
        options = {}

        if countdown is not None:
            options['countdown'] = countdown

        if queue:
            options['queue'] = queue

        logger.warning(
            "CELERY ENQUEUE: task=%s queue=%s",
            getattr(task, "name", task),
            queue,
        )

        return task.apply_async(
            args=args,
            kwargs=kwargs,
            **options,
        )

    except Exception as exc:
        if not allow_inline:
            logger.exception(
                'Celery enqueue failed for %s; dropping task',
                getattr(task, 'name', task),
            )
            return None

        logger.exception(
            'Celery enqueue failed for %s; running inline',
            getattr(task, 'name', task),
        )

        try:
            return task.apply(args=args, kwargs=kwargs)
        except Exception:
            logger.exception('Inline task also failed')
            return None