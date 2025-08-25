from django.urls import path
from . import views

app_name = 'medical_nlp'

urlpatterns = [
    path('', views.chat_interface, name='chat_interface'),
    path('api/analyze/', views.analyze_symptoms, name='analyze_symptoms'),
    path('api/analyze', views.analyze_symptoms, name='analyze_symptoms_no_slash'),  # Add URL without trailing slash
    path('train-model/', views.train_model_view, name='train_model'),
]
