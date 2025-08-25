from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Appointment, APPOINTMENT_STATUS_CHOICES

def is_admin(user):
    return user.is_superuser or user.is_staff

@login_required
@user_passes_test(is_admin)
def admin_appointments(request):
    """
    Admin view for managing all appointments
    """
    # Get all appointments ordered by date (most recent first)
    appointments = Appointment.objects.all().order_by('-date')
    
    # Filter by status if requested
    status_filter = request.GET.get('status')
    if status_filter and status_filter in dict(APPOINTMENT_STATUS_CHOICES):
        appointments = appointments.filter(status=status_filter)
    
    # Count appointments by status
    pending_count = Appointment.objects.filter(status='pending').count()
    approved_count = Appointment.objects.filter(status='approved').count()
    completed_count = Appointment.objects.filter(status='completed').count()
    cancelled_count = Appointment.objects.filter(status='cancelled').count()
    
    context = {
        'appointments': appointments,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'completed_count': completed_count,
        'cancelled_count': cancelled_count,
        'total_count': Appointment.objects.count(),
        'status_filter': status_filter,
    }
    
    return render(request, 'admin/admin_appointments.html', context)

@login_required
@user_passes_test(is_admin)
def update_appointment_status(request, appointment_id):
    """
    Admin view for updating appointment status
    """
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(APPOINTMENT_STATUS_CHOICES):
            old_status = appointment.status
            appointment.status = new_status
            appointment.save()
            
            # Add success message
            messages.success(
                request, 
                f"Appointment #{appointment.id} status updated from {old_status} to {new_status}"
            )
            
            # Redirect to the appointments page with the same filter if it exists
            status_filter = request.GET.get('status', '')
            if status_filter:
                return redirect(f'/admin-dashboard/appointments/?status={status_filter}')
            return redirect('admin_appointments')
    
    # If not POST or invalid status, redirect back to appointments
    return redirect('admin_appointments')
