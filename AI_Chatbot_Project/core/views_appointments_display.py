from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Appointment, Doctor

@login_required
def enhanced_appointments_view(request):
    """
    Enhanced view for displaying user appointments with doctor information
    """
    # Get user's appointments
    appointments = Appointment.objects.filter(user=request.user).order_by('-date')
    
    # For each hospital appointment without a doctor, try to find a matching doctor
    for appointment in appointments:
        if appointment.hospital and not appointment.doctor:
            # Try to find a doctor associated with this hospital
            doctors = Doctor.objects.filter(hospital=appointment.hospital.name)
            if doctors.exists():
                # Add doctor information to the template context for this appointment
                appointment.suggested_doctor = doctors.first()
    
    # Count appointments by status
    pending_count = appointments.filter(status='pending').count()
    approved_count = appointments.filter(status='approved').count()
    completed_count = appointments.filter(status='completed').count()
    cancelled_count = appointments.filter(status='cancelled').count()
    
    context = {
        'appointments': appointments,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'completed_count': completed_count,
        'cancelled_count': cancelled_count,
        'total_count': appointments.count(),
        'show_doctor_info': True,  # Flag to indicate we want to show doctor info
    }
    
    return render(request, 'user/appointments.html', context)
