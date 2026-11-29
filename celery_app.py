import os
import sys
from celery import Celery

# Add current directory to Python path
sys.path.insert(0, '/app')

# Import settings
try:
    from config.settings import settings
    broker_url = settings.CELERY_BROKER_URL
    backend_url = settings.CELERY_RESULT_BACKEND
except ImportError:
    # Fallback configuration
    broker_url = os.getenv('CELERY_BROKER_URL', 'redis://redis:6379/0')
    backend_url = os.getenv('CELERY_RESULT_BACKEND', 'redis://redis:6379/0')

# Create Celery instance
celery_app = Celery(
    "abordworks_tracker",
    broker=broker_url,
    backend=backend_url,
    include=[
        'apps.users.tasks',
        # Add more task modules as you create them
        # 'apps.time_tracking.tasks',
        # 'apps.reports.tasks',
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        'test-periodic-task': {
            'task': 'apps.users.tasks.send_welcome_email',
            'schedule': 300.0,  # Every 5 minutes
            'args': ('subhasis.bag@voyantcs.com', 'Test User')
        },
    },
)

# Test task
@celery_app.task
def test_task():
    return "Hello from Celery!"

if __name__ == '__main__':
    celery_app.start()