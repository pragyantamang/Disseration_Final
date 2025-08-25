"""
WSGI config for AI_Chatbot_Project project.

It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI_Chatbot_Project.settings')

application = get_wsgi_application()
