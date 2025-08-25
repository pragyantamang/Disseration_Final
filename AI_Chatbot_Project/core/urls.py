# core/urls.py

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from . import views_appointments
from . import views_api
from . import views_booking
from . import views_appointments_display
from .views import (
    AdminUserListView,
    AdminUserUpdateView,
    AdminUserDeleteView
)

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register_view, name='register'), 
    path('login/', views.login_view, name='login'),  
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/stats/', views.dashboard_stats, name='dashboard_stats'),   
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('appointments/', views_appointments_display.enhanced_appointments_view, name='appointments'),
    path('appointment/<int:doctor_id>/', views_booking.enhanced_book_appointment, name='appointment'),
    path('appointment/hospital/<int:hospital_id>/', views_booking.enhanced_book_hospital_appointment, name='hospital_appointment'),
    path('doctors/', views.doctors_list, name='doctors_list'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),  # ← Keep this one
    path('admin-dashboard/api/', views.admin_dashboard_api, name='admin_dashboard_api'),  # Real-time API
    path('logout/', views.logout_view, name='logout'),
    path('custom-admin/users/', AdminUserListView.as_view(), name='admin_user_list'),
    path('custom-admin/users/<int:user_id>/detail/', views.admin_user_detail, name='admin_user_detail'),
    path('custom-admin/users/<int:user_id>/', views.admin_user_detail, name='admin_user_detail_short'),
    path('custom-admin/users/<int:pk>/edit/', AdminUserUpdateView.as_view(), name='admin_user_edit'),
    path('custom-admin/users/<int:pk>/delete/', AdminUserDeleteView.as_view(), name='admin_user_delete'),
     path('custom-admin/doctors/', views.doctor_list, name='doctor_list'),
    path('custom-admin/doctors/add/', views.add_doctor, name='add_doctor'),
    path('custom-admin/doctors/edit/<int:doctor_id>/', views.edit_doctor, name='edit_doctor'),
    path('custom-admin/doctors/delete/<int:doctor_id>/', views.delete_doctor, name='delete_doctor'),
    path('custom-admin/hospitals/', views.hospital_list, name='hospital_list'),
    path('custom-admin/hospitals/add/', views.add_hospital, name='add_hospital'),
    path('custom-admin/hospitals/<int:hospital_id>/edit/', views.edit_hospital, name='edit_hospital'),
    path('custom-admin/hospitals/<int:hospital_id>/delete/', views.delete_hospital, name='delete_hospital'),
    path('doctors-hospitals/', views.doctors_and_hospitals_view, name='doctors_and_hospitals'),
    path('doctors-hospitals/stats/', views.doctors_hospitals_stats, name='doctors_hospitals_stats'),
    
    # Admin appointment management
    path('admin-dashboard/appointments/', views_appointments.admin_appointments, name='admin_appointments'),
    path('admin-dashboard/appointments/<int:appointment_id>/update/', views_appointments.update_appointment_status, name='update_appointment_status'),
    
    # Real-time API endpoints
    path('api/appointments/', views_api.api_appointments, name='api_appointments'),
    
    # Search functionality
    path('search/', views.global_search, name='global_search'),
    path('api/search/suggestions/', views.quick_search_suggestions, name='search_suggestions'),
    
    # User Rating functionality
    path('rate/doctor/<int:doctor_id>/', views.rate_doctor, name='rate_doctor'),
    path('rate/hospital/<int:hospital_id>/', views.rate_hospital, name='rate_hospital'),
    path('rating/user/<int:doctor_id>/', views.get_user_rating, name='get_user_rating_doctor'),
    path('rating/user/hospital/<int:hospital_id>/', views.get_user_rating, name='get_user_rating_hospital'),
    path('doctor/<int:doctor_id>/ratings/', views.doctor_ratings, name='doctor_ratings'),
    path('hospital/<int:hospital_id>/ratings/', views.hospital_ratings, name='hospital_ratings'),
    path('rating/<int:rating_id>/<str:action>/', views.vote_on_rating, name='vote_on_rating'),
]

