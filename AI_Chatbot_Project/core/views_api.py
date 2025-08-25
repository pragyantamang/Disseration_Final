from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from datetime import datetime
from .models import Appointment, Doctor

@login_required
def api_appointments(request):
    """
    API endpoint for real-time appointment data
    """
    # Get user's appointments
    appointments = Appointment.objects.filter(user=request.user).order_by('-date')
    
    # Count appointments by status
    pending_count = appointments.filter(status='pending').count()
    approved_count = appointments.filter(status='approved').count()
    completed_count = appointments.filter(status='completed').count()
    cancelled_count = appointments.filter(status='cancelled').count()
    
    # Format appointments for JSON response
    appointments_data = []
    for appointment in appointments:
        doctor_data = None
        if appointment.doctor:
            doctor_data = {
                'id': appointment.doctor.id,
                'name': appointment.doctor.name,
                'email': appointment.doctor.email,
                'hospital': appointment.doctor.hospital if hasattr(appointment.doctor, 'hospital') else None
            }
            
        hospital_data = None
        suggested_doctor = None
        if appointment.hospital:
            hospital_data = {
                'id': appointment.hospital.id,
                'name': appointment.hospital.name
            }
            
            # If no doctor is assigned, try to find a matching doctor for this hospital
            if not doctor_data:
                doctors = Doctor.objects.filter(hospital=appointment.hospital.name)
                if doctors.exists():
                    doctor = doctors.first()
                    suggested_doctor = {
                        'id': doctor.id,
                        'name': doctor.name,
                        'specialization': doctor.specialization
                    }
            
        appointments_data.append({
            'id': appointment.id,
            'date': appointment.date.strftime('%b %d, %Y'),
            'status': appointment.status,
            'doctor': doctor_data,
            'hospital': hospital_data,
            'suggested_doctor': suggested_doctor
        })
    
    # Return JSON response
    return JsonResponse({
        'stats': {
            'pending_count': pending_count,
            'approved_count': approved_count,
            'completed_count': completed_count,
            'cancelled_count': cancelled_count,
            'total_count': appointments.count(),
        },
        'appointments': appointments_data,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
