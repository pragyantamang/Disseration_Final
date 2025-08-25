# core/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from datetime import datetime
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
import json

from .forms import RegisterForm, ProfileForm, CustomUserChangeForm, DoctorForm, HospitalForm, AppointmentForm
from .models import CustomUser, Appointment, Doctor, Hospital, CHRONIC_DISEASE_CHOICES, DoctorRating, HospitalRating, RatingVote


def home(request):
    # Get real-time statistics for the home page
    doctor_count = Doctor.objects.count()
    hospital_count = Hospital.objects.count()
    appointment_count = Appointment.objects.count()
    specialty_count = Doctor.objects.values('specialization').distinct().count()
    
    # Calculate satisfaction rate based on completed appointments
    completed_appointments = Appointment.objects.filter(status='completed').count()
    total_appointments = Appointment.objects.count()
    satisfaction_rate = 98  # Default satisfaction rate
    if total_appointments > 0:
        # Calculate satisfaction based on completion rate, with a minimum of 85%
        completion_rate = (completed_appointments / total_appointments) * 100
        satisfaction_rate = max(85, min(98, int(completion_rate + 80)))  # Scale it appropriately
    
    context = {
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'appointment_count': appointment_count,
        'specialty_count': specialty_count,
        'satisfaction_rate': satisfaction_rate,
        'ai_support_hours': 24,  # Always available
    }
    
    return render(request, 'user/home.html', context)


def about(request):
    # Get real-time statistics for the about page
    doctor_count = Doctor.objects.count()
    hospital_count = Hospital.objects.count()
    appointment_count = Appointment.objects.count()
    
    context = {
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'appointment_count': appointment_count,
    }
    
    return render(request, 'user/about.html', context)


def services(request):
    return render(request, 'user/services.html')


def contact(request):
    # Get real-time statistics for the contact page
    doctor_count = Doctor.objects.count()
    hospital_count = Hospital.objects.count()
    appointment_count = Appointment.objects.count()
    
    # Calculate user satisfaction based on appointment completion rate
    completed_appointments = Appointment.objects.filter(status='completed').count()
    total_appointments = Appointment.objects.count()
    
    # Calculate satisfaction rating (scale to 4.0-5.0 range)
    if total_appointments > 0:
        completion_rate = completed_appointments / total_appointments
        # Scale completion rate to satisfaction score (4.0-5.0 range)
        satisfaction_score = 4.0 + (completion_rate * 1.0)  # Maps 0-100% to 4.0-5.0
        satisfaction_rating = f"{satisfaction_score:.1f}/5"
    else:
        satisfaction_rating = "4.8/5"  # Default rating
    
    # Average response time (static for now, could be dynamic based on support tickets)
    avg_response_time = "< 5 min"  # AI responses are near-instant
    
    context = {
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'appointment_count': appointment_count,
        'satisfaction_rating': satisfaction_rating,
        'avg_response_time': avg_response_time,
    }
    
    return render(request, 'user/contact.html', context)


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'user/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        login_input = request.POST['login']
        password = request.POST['password']

        user = authenticate(request, username=login_input, password=password)

        if user is None:
            try:
                user_obj = CustomUser.objects.get(phone_number=login_input)
                user = authenticate(request, username=user_obj.email, password=password)
            except CustomUser.DoesNotExist:
                user = None

        if user and user.is_active:
            auth_login(request, user)
            if user.is_superuser or user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('dashboard')
        else:
            return render(request, 'user/login.html', {'error': 'Invalid credentials'})

    return render(request, 'user/login.html')


@login_required
def dashboard(request):
    # Get upcoming appointments for the user
    upcoming_appointments = Appointment.objects.filter(
        user=request.user,
        date__gte=datetime.now().date(),
        status__in=['pending', 'approved']
    ).order_by('date')[:3]  # Limit to 3 upcoming appointments
    
    # Get real-time statistics for the dashboard
    doctor_count = Doctor.objects.count()
    hospital_count = Hospital.objects.count()
    specialty_count = Doctor.objects.values('specialization').distinct().count()
    
    context = {
        'upcoming_appointments': upcoming_appointments,
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'specialty_count': specialty_count,
        'ai_support': '24/7'  # This is a static value
    }
    
    return render(request, 'user/dashboard.html', context)


@login_required
def dashboard_stats(request):
    """
    API endpoint to provide real-time dashboard statistics
    """
    # Get real-time statistics for the dashboard
    doctor_count = Doctor.objects.count()
    hospital_count = Hospital.objects.count()
    specialty_count = Doctor.objects.values('specialization').distinct().count()
    
    # Return JSON response with current stats
    return JsonResponse({
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'specialty_count': specialty_count,
        'ai_support': '24/7'  # This is a static value
    })


@login_required
def admin_dashboard(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('dashboard')

    from datetime import datetime, timedelta
    
    # === REAL-TIME CORE STATISTICS ===
    total_users = CustomUser.objects.filter(is_staff=False, is_superuser=False).count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    total_hospitals = Hospital.objects.count()
    
    # === ACTIVE USER METRICS ===
    total_active_users = CustomUser.objects.filter(
        is_active=True, 
        is_staff=False, 
        is_superuser=False
    ).count()
    
    # === APPOINTMENT ANALYTICS ===
    pending_appointments = Appointment.objects.filter(status='pending').count()
    completed_appointments = Appointment.objects.filter(status='completed').count()
    cancelled_appointments = Appointment.objects.filter(status='cancelled').count()
    approved_appointments = Appointment.objects.filter(status='approved').count()
    
    # === TIME-BASED ANALYTICS ===
    today = datetime.now().date()
    this_week = datetime.now() - timedelta(days=7)
    this_month = datetime.now() - timedelta(days=30)
    
    # Today's metrics
    today_users = CustomUser.objects.filter(
        date_joined__date=today,
        is_staff=False,
        is_superuser=False
    ).count()
    
    today_doctors = Doctor.objects.filter(created_at__date=today).count()
    today_appointments = Appointment.objects.filter(date=today).count()
    
    # Weekly metrics
    weekly_users = CustomUser.objects.filter(
        date_joined__gte=this_week,
        is_staff=False,
        is_superuser=False
    ).count()
    
    weekly_doctors = Doctor.objects.filter(created_at__gte=this_week).count()
    weekly_hospitals = Hospital.objects.filter(created_at__gte=this_week).count()
    
    # Monthly metrics
    monthly_users = CustomUser.objects.filter(
        date_joined__gte=this_month,
        is_staff=False,
        is_superuser=False
    ).count()
    
    monthly_doctors = Doctor.objects.filter(created_at__gte=this_month).count()
    monthly_hospitals = Hospital.objects.filter(created_at__gte=this_month).count()
    
    # === GROWTH CALCULATIONS ===
    # Calculate user growth percentage (compared to last month)
    last_month = datetime.now() - timedelta(days=60)
    prev_month_users = CustomUser.objects.filter(
        date_joined__gte=last_month,
        date_joined__lt=this_month,
        is_staff=False,
        is_superuser=False
    ).count()
    
    user_growth = 0
    if prev_month_users > 0:
        user_growth = ((monthly_users - prev_month_users) / prev_month_users) * 100
    
    # === SPECIALTY ANALYTICS ===
    specialty_stats = {}
    for choice in CHRONIC_DISEASE_CHOICES:
        specialty_name = choice[0]
        doctor_count = Doctor.objects.filter(specialization=specialty_name).count()
        user_count = CustomUser.objects.filter(
            chronic_disease_type=specialty_name,
            is_staff=False,
            is_superuser=False
        ).count()
        specialty_stats[choice[1]] = {
            'doctors': doctor_count,
            'patients': user_count
        }
    
    # === HOSPITAL TYPE DISTRIBUTION ===
    government_hospitals = Hospital.objects.filter(type='government').count()
    private_hospitals = Hospital.objects.filter(type='private').count()
    
    # === RECENT ACTIVITY (Enhanced with real data) ===
    recent_activities = []
    
    # Recent user registrations
    if today_users > 0:
        recent_activities.append({
            'action': 'New User Registrations',
            'description': f'{today_users} new users registered today',
            'time': 'Today',
            'icon': 'fas fa-user-plus',
            'type': 'success',
            'count': today_users
        })
    
    # Recent doctor additions
    if today_doctors > 0:
        recent_activities.append({
            'action': 'Doctor Registration',
            'description': f'{today_doctors} new doctors added today',
            'time': 'Today',
            'icon': 'fas fa-user-md',
            'type': 'info',
            'count': today_doctors
        })
    
    # Recent appointments
    if today_appointments > 0:
        recent_activities.append({
            'action': 'Appointments Scheduled',
            'description': f'{today_appointments} appointments scheduled for today',
            'time': 'Today',
            'icon': 'fas fa-calendar-check',
            'type': 'warning',
            'count': today_appointments
        })
    
    # Weekly summary
    if weekly_users > 0:
        recent_activities.append({
            'action': 'Weekly Growth',
            'description': f'{weekly_users} new users this week',
            'time': 'This week',
            'icon': 'fas fa-chart-line',
            'type': 'info',
            'count': weekly_users
        })
    
    # If no recent activity, show system status
    if not recent_activities:
        recent_activities = [
            {
                'action': 'System Status',
                'description': 'All systems operational and ready',
                'time': 'Now',
                'icon': 'fas fa-shield-alt',
                'type': 'success',
                'count': 0
            },
            {
                'action': 'Database Health',
                'description': f'Managing {total_users + total_doctors} active records',
                'time': 'Continuous',
                'icon': 'fas fa-database',
                'type': 'info',
                'count': total_users + total_doctors
            }
        ]
    
    # === PERFORMANCE METRICS ===
    avg_appointments_per_doctor = 0
    if total_doctors > 0:
        avg_appointments_per_doctor = round(total_appointments / total_doctors, 1)
    
    avg_patients_per_hospital = 0
    if total_hospitals > 0:
        avg_patients_per_hospital = round(total_users / total_hospitals, 1)
    
    # === CONTEXT FOR TEMPLATE ===
    context = {
        # Core Statistics
        'total_users': total_users,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'total_hospitals': total_hospitals,
        'total_active_users': total_active_users,
        
        # Appointment Analytics
        'pending_appointments': pending_appointments,
        'completed_appointments': completed_appointments,
        'cancelled_appointments': cancelled_appointments,
        'approved_appointments': approved_appointments,
        'scheduled_appointments': approved_appointments,  # Alias for template
        
        # Time-based Metrics
        'today_users': today_users,
        'today_doctors': today_doctors,
        'today_appointments': today_appointments,
        'weekly_users': weekly_users,
        'weekly_doctors': weekly_doctors,
        'weekly_hospitals': weekly_hospitals,
        'monthly_users': monthly_users,
        'monthly_doctors': monthly_doctors,
        'monthly_hospitals': monthly_hospitals,
        
        # Growth Analytics
        'user_growth': round(user_growth, 1),
        'user_growth_positive': user_growth >= 0,
        
        # Hospital Analytics
        'government_hospitals': government_hospitals,
        'private_hospitals': private_hospitals,
        
        # Specialty Statistics
        'specialty_stats': specialty_stats,
        
        # Performance Metrics
        'avg_appointments_per_doctor': avg_appointments_per_doctor,
        'avg_patients_per_hospital': avg_patients_per_hospital,
        
        # Activity Feed
        'admin_activities': recent_activities,
        'recent_activities': recent_activities[:5],  # Limit to 5 most recent
        
        # System Information
        'current_date': datetime.now(),
        'system_uptime': '99.9%',  # This would come from monitoring
        'active_sessions': total_active_users,
        
        # Quick Access Data
        'recent_users': monthly_users,
        'recent_doctors': monthly_doctors,
        'recent_hospitals': monthly_hospitals,
        'doctors': Doctor.objects.all()[:10],  # Limit for performance
        
        # Dashboard Meta
        'dashboard_version': '2.0.0',
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }

    return render(request, 'admin/admin_dashboard.html', context)


@login_required
def profile_view(request):
    # Get user's appointments
    appointments = Appointment.objects.filter(user=request.user).order_by('-date')
    recent_appointments = appointments[:3]  # Get the 3 most recent appointments
    
    # Count unique doctors visited
    doctors_visited = appointments.values('doctor').distinct().count()
    
    # Get recommended doctors based on user's chronic disease
    recommended_doctors = []
    if request.user.chronic_disease_type:
        # Get doctors with the same specialization and order by average rating
        recommended_doctors = Doctor.objects.filter(
            specialization=request.user.chronic_disease_type
        )
        # Sort by average rating (highest first) and take top 3
        recommended_doctors = sorted(
            recommended_doctors, 
            key=lambda x: x.average_rating, 
            reverse=True
        )[:3]
    
    context = {
        'appointments_count': appointments.count(),
        'doctors_visited': doctors_visited,
        'reviews_count': 0,  # Placeholder for future review functionality
        'recent_appointments': recent_appointments,
        'recommended_doctors': recommended_doctors
    }
    
    return render(request, 'user/profile.html', context)


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'user/edit_profile.html', {'form': form})


@login_required
def appointments_view(request):
    return render(request, 'user/appointments.html')


def doctors_list(request):
    doctors = CustomUser.objects.filter(is_doctor=True)
    return render(request, 'user/doctors_list.html', {'doctors': doctors})


def logout_view(request):
    auth_logout(request)
    return redirect('home')


@method_decorator(login_required, name='dispatch')
class AdminUserListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = CustomUser
    template_name = 'admin/user_list.html'
    context_object_name = 'users'

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def get_queryset(self):
        # Exclude staff/superusers from user list
        return CustomUser.objects.filter(is_staff=False, is_superuser=False)


@login_required
def admin_user_detail(request, user_id):
    """
    Premium user detail view with comprehensive user information
    """
    user = get_object_or_404(CustomUser, id=user_id, is_staff=False, is_superuser=False)
    
    # Get user's appointment history
    appointments = Appointment.objects.filter(user=user).select_related('doctor', 'hospital').order_by('-date')
    
    # Calculate statistics
    total_appointments = appointments.count()
    completed_appointments = appointments.filter(status='completed').count()
    pending_appointments = appointments.filter(status='pending').count()
    cancelled_appointments = appointments.filter(status='cancelled').count()
    
    # Get unique doctors visited
    doctors_visited = appointments.values('doctor').distinct().count()
    
    # Get recent activity
    recent_appointments = appointments[:5]
    
    # Calculate user engagement metrics
    import datetime
    from datetime import timedelta
    
    # Check if user is recently active (logged in within last 30 days)
    thirty_days_ago = datetime.datetime.now() - timedelta(days=30)
    is_recently_active = user.last_login and user.last_login.date() >= thirty_days_ago.date() if user.last_login else False
    
    # Get account age
    account_age_days = (datetime.datetime.now().date() - user.created_at.date()).days
    
    context = {
        'user_detail': user,
        'appointments': recent_appointments,
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'pending_appointments': pending_appointments,
        'cancelled_appointments': cancelled_appointments,
        'doctors_visited': doctors_visited,
        'is_recently_active': is_recently_active,
        'account_age_days': account_age_days,
        'user_full_name': user.get_full_name() or user.name or f'User {user.id}',
    }
    
    return render(request, 'admin/user_detail.html', context)


class AdminUserUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = CustomUser
    form_class = CustomUserChangeForm
    template_name = 'admin/edit_user.html'
    success_url = reverse_lazy('admin_user_list')

    def test_func(self):
        return self.request.user.is_superuser


class AdminUserDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = CustomUser
    template_name = 'admin/confirm_delete.html'
    success_url = reverse_lazy('admin_user_list')

    def test_func(self):
        return self.request.user.is_superuser


def doctor_list(request):
    doctors = Doctor.objects.all()
    return render(request, 'admin/doctor_list.html', {'doctors': doctors})


def add_doctor(request):
    if request.method == 'POST':
        form = DoctorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('doctor_list')
    else:
        form = DoctorForm()
    return render(request, 'admin/add_doctor.html', {'form': form})


def edit_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        form = DoctorForm(request.POST, request.FILES, instance=doctor)
        if form.is_valid():
            form.save()
            return redirect('doctor_list')
    else:
        form = DoctorForm(instance=doctor)
    return render(request, 'admin/edit_doctor.html', {'form': form, 'doctor': doctor})


def delete_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        doctor.delete()
        return redirect('doctor_list')
    return render(request, 'admin/delete_doctor.html', {'doctor': doctor})


def is_admin(user):
    return user.is_superuser or user.is_staff


@login_required
@user_passes_test(is_admin)
def hospital_list(request):
    hospitals = Hospital.objects.all()
    return render(request, 'admin/hospital_list.html', {'hospitals': hospitals})


@login_required
@user_passes_test(is_admin)
def add_hospital(request):
    if request.method == 'POST':
        form = HospitalForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('hospital_list')
    else:
        form = HospitalForm()
    return render(request, 'admin/add_hospital.html', {'form': form})


@login_required
@user_passes_test(is_admin)
def edit_hospital(request, hospital_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    if request.method == 'POST':
        form = HospitalForm(request.POST, request.FILES, instance=hospital)
        if form.is_valid():
            form.save()
            return redirect('hospital_list')
    else:
        form = HospitalForm(instance=hospital)
    return render(request, 'admin/edit_hospital.html', {'form': form, 'hospital': hospital})


@login_required
@user_passes_test(is_admin)
def delete_hospital(request, hospital_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    if request.method == 'POST':
        hospital.delete()
        return redirect('hospital_list')
    return render(request, 'admin/delete_hospital.html', {'hospital': hospital})


def doctors_and_hospitals_view(request):
    selected_condition = request.GET.get('condition')
    view_type = request.GET.get('view')

    # Get all doctors and hospitals
    all_doctors = Doctor.objects.all()
    all_hospitals = Hospital.objects.all()
    
    if selected_condition:
        # Filter doctors by specialization
        doctors = all_doctors.filter(specialization=selected_condition)
        
        # For hospitals, filter by the selected condition
        # This will show only hospitals related to the specific condition
        hospitals = Hospital.objects.filter(specialties__name__iexact=selected_condition).distinct()
        
        # If no hospitals found with the exact specialty name, try to match by related terms
        if not hospitals.exists():
            # For example, if condition is 'diabetes', look for hospitals with specialties like 'endocrinology'
            related_terms = {
                'diabetes': ['endocrinology', 'diabetes', 'metabolic'],
                'hypertension': ['cardiology', 'hypertension', 'heart'],
                'asthma': ['pulmonology', 'respiratory', 'asthma', 'lung'],
                'arthritis': ['rheumatology', 'orthopedic', 'arthritis', 'joint'],
                'kidney': ['nephrology', 'kidney', 'renal', 'urology'],
                'cancer': ['oncology', 'cancer', 'radiation', 'chemotherapy']
            }
            
            # Get related terms for the selected condition
            terms = related_terms.get(selected_condition, [selected_condition])
            
            # Create a query to find hospitals with related specialties
            from django.db import models
            query = models.Q()
            for term in terms:
                query |= models.Q(specialties__name__icontains=term)
            
            # Apply the query
            hospitals = Hospital.objects.filter(query).distinct()
            
            # If still no hospitals found, show a limited number of hospitals (not all)
            if not hospitals.exists():
                # Show at most 3 hospitals as examples
                hospitals = all_hospitals[:3]
    else:
        doctors = all_doctors
        hospitals = all_hospitals

    # Apply view type filter
    if view_type == "doctors":
        hospitals = []  # Hide hospitals
    elif view_type == "hospitals":
        doctors = []  # Hide doctors

    # Get real-time statistics
    doctor_count = all_doctors.count()
    hospital_count = all_hospitals.count()
    specialty_count = Doctor.objects.values('specialization').distinct().count()
    
    return render(request, 'user/doctors_and_hospitals.html', {
        'doctors': doctors,
        'hospitals': hospitals,
        'selected_condition': selected_condition,
        'view_type': view_type,
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'specialty_count': specialty_count,
    })
    
def doctors_hospitals_stats(request):
    """
    API endpoint to provide real-time statistics for doctors and hospitals page
    """
    selected_condition = request.GET.get('condition')
    
    # Get base queryset
    doctors_qs = Doctor.objects.all()
    hospitals_qs = Hospital.objects.all()
    
    # Apply condition filter if provided
    if selected_condition:
        doctors_qs = doctors_qs.filter(specialization=selected_condition)
        
        # For hospitals, filter by the selected condition
        hospitals_qs = Hospital.objects.filter(specialties__name__iexact=selected_condition).distinct()
        
        # If no hospitals found with the exact specialty name, try to match by related terms
        if not hospitals_qs.exists():
            # For example, if condition is 'diabetes', look for hospitals with specialties like 'endocrinology'
            related_terms = {
                'diabetes': ['endocrinology', 'diabetes', 'metabolic'],
                'hypertension': ['cardiology', 'hypertension', 'heart'],
                'asthma': ['pulmonology', 'respiratory', 'asthma', 'lung'],
                'arthritis': ['rheumatology', 'orthopedic', 'arthritis', 'joint'],
                'kidney': ['nephrology', 'kidney', 'renal', 'urology'],
                'cancer': ['oncology', 'cancer', 'radiation', 'chemotherapy']
            }
            
            # Get related terms for the selected condition
            terms = related_terms.get(selected_condition, [selected_condition])
            
            # Create a query to find hospitals with related specialties
            from django.db import models
            query = models.Q()
            for term in terms:
                query |= models.Q(specialties__name__icontains=term)
            
            # Apply the query
            hospitals_qs = Hospital.objects.filter(query).distinct()
            
            # If still no hospitals found, show a limited number of hospitals (not all)
            if not hospitals_qs.exists():
                # Show at most 3 hospitals as examples
                hospitals_qs = Hospital.objects.all()[:3]
    
    # Get counts
    doctor_count = doctors_qs.count()
    hospital_count = hospitals_qs.count()
    specialty_count = Doctor.objects.values('specialization').distinct().count()
    
    # Return JSON response with current stats
    return JsonResponse({
        'doctor_count': doctor_count,
        'hospital_count': hospital_count,
        'specialty_count': specialty_count,
        'support': '24/7',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

@login_required
def book_appointment(request, doctor_id):
    """
    View for booking an appointment with a doctor
    """
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.user = request.user
            
            # Find the doctor user account or use None
            doctor_user = CustomUser.objects.filter(email=doctor.email).first()
            appointment.doctor = doctor_user
            
            # Set hospital if available
            hospital_name = doctor.hospital
            hospital = Hospital.objects.filter(name=hospital_name).first()
            appointment.hospital = hospital
            
            appointment.status = 'pending'
            appointment.save()
            
            messages.success(request, f"Appointment with Dr. {doctor.name} scheduled successfully for {appointment.date}. Status: Pending confirmation.")
            return redirect('appointments')
    else:
        form = AppointmentForm()
    
    context = {
        'form': form,
        'doctor': doctor,
    }
    return render(request, 'user/book_appointment.html', context)

@login_required
def book_hospital_appointment(request, hospital_id):
    """
    View for booking an appointment with a hospital
    """
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.user = request.user
            appointment.hospital = hospital
            appointment.status = 'pending'
            appointment.save()
            
            messages.success(request, f"Appointment at {hospital.name} scheduled successfully for {appointment.date}. Status: Pending confirmation.")
            return redirect('appointments')
    else:
        form = AppointmentForm()
    
    context = {
        'form': form,
        'hospital': hospital,
    }
    return render(request, 'user/book_hospital_appointment.html', context)


@login_required
def admin_dashboard_api(request):
    """
    Real-time API endpoint for admin dashboard statistics
    Returns JSON with current system metrics
    """
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    from datetime import datetime, timedelta
    
    # === REAL-TIME CORE STATISTICS ===
    total_users = CustomUser.objects.filter(is_staff=False, is_superuser=False).count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    total_hospitals = Hospital.objects.count()
    
    # === ACTIVE USER METRICS ===
    total_active_users = CustomUser.objects.filter(
        is_active=True, 
        is_staff=False, 
        is_superuser=False
    ).count()
    
    # === APPOINTMENT ANALYTICS ===
    pending_appointments = Appointment.objects.filter(status='pending').count()
    completed_appointments = Appointment.objects.filter(status='completed').count()
    cancelled_appointments = Appointment.objects.filter(status='cancelled').count()
    approved_appointments = Appointment.objects.filter(status='approved').count()
    
    # === TODAY'S METRICS ===
    today = datetime.now().date()
    today_users = CustomUser.objects.filter(
        date_joined__date=today,
        is_staff=False,
        is_superuser=False
    ).count()
    
    today_doctors = Doctor.objects.filter(created_at__date=today).count()
    today_appointments = Appointment.objects.filter(date=today).count()
    
    # === GROWTH CALCULATIONS ===
    this_month = datetime.now() - timedelta(days=30)
    monthly_users = CustomUser.objects.filter(
        date_joined__gte=this_month,
        is_staff=False,
        is_superuser=False
    ).count()
    
    # === RETURN JSON RESPONSE ===
    return JsonResponse({
        'success': True,
        'timestamp': datetime.now().isoformat(),
        'core_stats': {
            'total_users': total_users,
            'total_doctors': total_doctors,
            'total_appointments': total_appointments,
            'total_hospitals': total_hospitals,
            'total_active_users': total_active_users
        },
        'appointment_stats': {
            'pending': pending_appointments,
            'completed': completed_appointments,
            'cancelled': cancelled_appointments,
            'approved': approved_appointments,
            'scheduled': approved_appointments
        },
        'today_stats': {
            'users': today_users,
            'doctors': today_doctors,
            'appointments': today_appointments
        },
        'growth': {
            'monthly_users': monthly_users,
            'user_growth_positive': monthly_users > 0
        },
        'system': {
            'uptime': '99.9%',
            'active_sessions': total_active_users,
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    })


def global_search(request):
    """
    Global search functionality that searches across doctors, hospitals, and users
    Supports both AJAX and regular HTTP requests
    """
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'all')  # all, doctors, hospitals, users
    page = request.GET.get('page', 1)
    
    results = {
        'doctors': [],
        'hospitals': [],
        'users': [],
        'query': query,
        'total_results': 0,
    }
    
    if query:
        # Build search queries - prioritize exact name matches
        search_terms = query.strip().split()
        
        # Search Doctors
        if search_type in ['all', 'doctors']:
            doctor_query = Q()
            
            # First try exact name match (highest priority)
            doctor_query |= Q(name__icontains=query.strip())
            
            # If searching for multiple terms, also check individual terms in name
            for term in search_terms:
                if len(term) >= 2:  # Only search terms with 2+ characters
                    doctor_query |= Q(name__icontains=term)
            
            # Only search other fields if it's clearly not a name search
            if not any(term.replace('.', '').replace('dr', '').strip().isalpha() and len(term) > 2 for term in search_terms):
                for term in search_terms:
                    doctor_query |= (
                        Q(specialization__icontains=term) |
                        Q(hospital__icontains=term)
                    )
            
            doctors = Doctor.objects.filter(doctor_query).distinct()[:20]
            results['doctors'] = [{
                'id': doctor.id,
                'name': doctor.name,
                'specialization': doctor.get_specialization_display(),
                'hospital': doctor.hospital,
                'email': doctor.email,
                'phone': doctor.phone,
                'rating': doctor.average_rating,
                'photo_url': doctor.photo.url if doctor.photo else None,
                'type': 'doctor',
                'url': f'/appointment/{doctor.id}/',
            } for doctor in doctors]
        
        # Search Hospitals
        if search_type in ['all', 'hospitals']:
            hospital_query = Q()
            
            # First try exact name match (highest priority)
            hospital_query |= Q(name__icontains=query.strip())
            
            # If searching for multiple terms, also check individual terms in name
            for term in search_terms:
                if len(term) >= 2:  # Only search terms with 2+ characters
                    hospital_query |= Q(name__icontains=term)
            
            # Only search other fields if it's clearly not a name search
            if not any(term.replace('.', '').strip().isalpha() and len(term) > 2 for term in search_terms):
                for term in search_terms:
                    hospital_query |= (
                        Q(type__icontains=term) |
                        Q(address__icontains=term) |
                        Q(specialties__name__icontains=term)
                    )
            
            hospitals = Hospital.objects.filter(hospital_query).distinct()[:20]
            results['hospitals'] = [{
                'id': hospital.id,
                'name': hospital.name,
                'type': hospital.get_type_display(),
                'address': hospital.address,
                'email': hospital.email,
                'phone': hospital.phone,
                'rating': hospital.average_rating,
                'photo_url': hospital.photo.url if hospital.photo else None,
                'specialties': [spec.name for spec in hospital.specialties.all()[:3]],
                'type_label': 'hospital',
                'url': f'/appointment/hospital/{hospital.id}/',
            } for hospital in hospitals]
        
        # Search Users (only for admin users)
        if search_type in ['all', 'users'] and (request.user.is_staff or request.user.is_superuser):
            user_query = Q()
            for term in search_terms:
                user_query |= (
                    Q(name__icontains=term) |
                    Q(email__icontains=term) |
                    Q(phone_number__icontains=term) |
                    Q(chronic_disease_type__icontains=term)
                )
            
            users = CustomUser.objects.filter(
                user_query,
                is_staff=False,
                is_superuser=False
            ).distinct()[:20]
            
            results['users'] = [{
                'id': user.id,
                'name': user.name or user.email.split('@')[0],
                'email': user.email,
                'phone': user.phone_number,
                'chronic_condition': user.get_chronic_disease_type_display(),
                'date_joined': user.date_joined.strftime('%Y-%m-%d'),
                'is_active': user.is_active,
                'profile_photo_url': user.profile_photo.url if user.profile_photo else None,
                'type_label': 'user',
                'url': f'/admin/user/{user.id}/',
            } for user in users]
        
        # Calculate total results
        results['total_results'] = (
            len(results['doctors']) + 
            len(results['hospitals']) + 
            len(results['users'])
        )
    
    # Return JSON for AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse(results)
    
    # Return HTML template for regular requests
    context = {
        'search_results': results,
        'search_query': query,
        'search_type': search_type,
    }
    
    return render(request, 'user/search_results.html', context)


def quick_search_suggestions(request):
    """
    Provides quick search suggestions for autocomplete functionality
    """
    query = request.GET.get('q', '').strip()
    limit = int(request.GET.get('limit', 5))
    
    suggestions = []
    
    if query and len(query) >= 2:
        # Doctor name suggestions
        doctors = Doctor.objects.filter(
            name__icontains=query
        ).values('name', 'specialization')[:limit]
        
        for doctor in doctors:
            suggestions.append({
                'text': doctor['name'],
                'subtitle': f"Dr. - {doctor['specialization']}",
                'type': 'doctor',
                'icon': 'fas fa-user-md'
            })
        
        # Hospital name suggestions
        hospitals = Hospital.objects.filter(
            name__icontains=query
        ).values('name', 'type')[:limit]
        
        for hospital in hospitals:
            suggestions.append({
                'text': hospital['name'],
                'subtitle': f"Hospital - {hospital['type']}",
                'type': 'hospital',
                'icon': 'fas fa-hospital'
            })
        
        # Specialty suggestions
        from .models import CHRONIC_DISEASE_CHOICES
        for choice in CHRONIC_DISEASE_CHOICES:
            if query.lower() in choice[1].lower():
                suggestions.append({
                    'text': choice[1],
                    'subtitle': 'Medical Specialty',
                    'type': 'specialty',
                    'icon': 'fas fa-stethoscope'
                })
                if len(suggestions) >= limit * 2:
                    break
    
    return JsonResponse({
        'suggestions': suggestions[:limit * 2],
        'query': query
    })

# User Rating Functions
@login_required
def rate_doctor(request, doctor_id):
    """Allow users to rate a doctor"""
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    if request.method == 'POST':
        rating_value = request.POST.get('rating')
        review = request.POST.get('review', '')
        
        if rating_value:
            rating_value = int(rating_value)
            if 1 <= rating_value <= 5:
                # Check if user already rated this doctor
                existing_rating, created = DoctorRating.objects.get_or_create(
                    doctor=doctor,
                    user=request.user,
                    defaults={'rating': rating_value, 'review': review}
                )
                
                if not created:
                    # Update existing rating
                    existing_rating.rating = rating_value
                    existing_rating.review = review
                    existing_rating.save()
                
                messages.success(request, f'Thank you for rating Dr. {doctor.name}!')
                return redirect('doctors_and_hospitals')
            else:
                messages.error(request, 'Rating must be between 1 and 5.')
        else:
            messages.error(request, 'Please select a rating.')
    
    # Get existing reviews for this doctor
    existing_reviews = DoctorRating.objects.filter(doctor=doctor).exclude(review='').select_related('user').order_by('-created_at')[:5]
    
    # Get user's existing rating if any
    user_rating = None
    try:
        user_rating = DoctorRating.objects.get(doctor=doctor, user=request.user)
    except DoctorRating.DoesNotExist:
        pass
    
    # Render the rating form for GET requests
    context = {
        'doctor': doctor,
        'existing_reviews': existing_reviews,
        'user_rating': user_rating,
    }
    return render(request, 'user/rate_doctor.html', context)

@login_required
def rate_hospital(request, hospital_id):
    """Allow users to rate a hospital"""
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    if request.method == 'POST':
        rating_value = request.POST.get('rating')
        review = request.POST.get('review', '')
        
        if rating_value:
            rating_value = int(rating_value)
            if 1 <= rating_value <= 5:
                # Check if user already rated this hospital
                existing_rating, created = HospitalRating.objects.get_or_create(
                    hospital=hospital,
                    user=request.user,
                    defaults={'rating': rating_value, 'review': review}
                )
                
                if not created:
                    # Update existing rating
                    existing_rating.rating = rating_value
                    existing_rating.review = review
                    existing_rating.save()
                
                messages.success(request, f'Thank you for rating {hospital.name}!')
                return redirect('doctors_and_hospitals')
            else:
                messages.error(request, 'Rating must be between 1 and 5.')
        else:
            messages.error(request, 'Please select a rating.')
    
    # Get existing reviews for this hospital
    existing_reviews = HospitalRating.objects.filter(hospital=hospital).exclude(review='').select_related('user').order_by('-created_at')[:5]
    
    # Get user's existing rating if any
    user_rating = None
    try:
        user_rating = HospitalRating.objects.get(hospital=hospital, user=request.user)
    except HospitalRating.DoesNotExist:
        pass
    
    # Render the rating form for GET requests
    context = {
        'hospital': hospital,
        'existing_reviews': existing_reviews,
        'user_rating': user_rating,
    }
    return render(request, 'user/rate_hospital.html', context)

@login_required
def get_user_rating(request, doctor_id=None, hospital_id=None):
    """Get user's existing rating for a doctor or hospital"""
    if doctor_id:
        try:
            rating = DoctorRating.objects.get(doctor_id=doctor_id, user=request.user)
            return JsonResponse({
                'rating': rating.rating,
                'review': rating.review
            })
        except DoctorRating.DoesNotExist:
            return JsonResponse({'rating': None, 'review': ''})
    
    elif hospital_id:
        try:
            rating = HospitalRating.objects.get(hospital_id=hospital_id, user=request.user)
            return JsonResponse({
                'rating': rating.rating,
                'review': rating.review
            })
        except HospitalRating.DoesNotExist:
            return JsonResponse({'rating': None, 'review': ''})
    
    return JsonResponse({'error': 'Invalid request'})

def doctor_ratings(request, doctor_id):
    """Display all ratings for a specific doctor"""
    doctor = get_object_or_404(Doctor, id=doctor_id)
    ratings = DoctorRating.objects.filter(doctor=doctor).order_by('-created_at')
    
    context = {
        'doctor': doctor,
        'ratings': ratings,
        'average_rating': doctor.average_rating,
        'rating_count': doctor.rating_count
    }
    
    return render(request, 'user/doctor_ratings.html', context)

def hospital_ratings(request, hospital_id):
    """Display all ratings for a specific hospital"""
    hospital = get_object_or_404(Hospital, id=hospital_id)
    ratings = HospitalRating.objects.filter(hospital=hospital).order_by('-created_at')
    
    context = {
        'hospital': hospital,
        'ratings': ratings,
        'average_rating': hospital.average_rating,
        'rating_count': hospital.rating_count
    }
    
    return render(request, 'user/hospital_ratings.html', context)

@login_required
def vote_on_rating(request, rating_id, action):
    """Handle like/dislike votes on ratings"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'})
    
    try:
        # Get the rating (check both doctor and hospital ratings)
        doctor_rating = None
        hospital_rating = None
        
        try:
            doctor_rating = DoctorRating.objects.get(id=rating_id)
        except DoctorRating.DoesNotExist:
            try:
                hospital_rating = HospitalRating.objects.get(id=rating_id)
            except HospitalRating.DoesNotExist:
                return JsonResponse({'success': False, 'message': 'Rating not found'})
        
        # Validate action
        if action not in ['like', 'dislike']:
            return JsonResponse({'success': False, 'message': 'Invalid action'})
        
        # Check if user already voted on this rating
        existing_vote = None
        if doctor_rating:
            existing_vote = RatingVote.objects.filter(doctor_rating=doctor_rating, user=request.user).first()
        elif hospital_rating:
            existing_vote = RatingVote.objects.filter(hospital_rating=hospital_rating, user=request.user).first()
        
        user_action = None
        
        if existing_vote:
            if existing_vote.vote_type == action:
                # User is removing their vote
                existing_vote.delete()
                message = f"Removed your {action}"
            else:
                # User is changing their vote
                existing_vote.vote_type = action
                existing_vote.save()
                user_action = action
                message = f"Changed to {action}"
        else:
            # User is voting for the first time
            vote_data = {
                'user': request.user,
                'vote_type': action
            }
            if doctor_rating:
                vote_data['doctor_rating'] = doctor_rating
            elif hospital_rating:
                vote_data['hospital_rating'] = hospital_rating
            
            RatingVote.objects.create(**vote_data)
            user_action = action
            message = f"You {action}d this review"
        
        # Get updated counts
        if doctor_rating:
            likes_count = doctor_rating.likes_count
            dislikes_count = doctor_rating.dislikes_count
        elif hospital_rating:
            likes_count = hospital_rating.likes_count
            dislikes_count = hospital_rating.dislikes_count
        
        return JsonResponse({
            'success': True,
            'message': message,
            'likes_count': likes_count,
            'dislikes_count': dislikes_count,
            'user_action': user_action
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error processing vote: {str(e)}'
        })
