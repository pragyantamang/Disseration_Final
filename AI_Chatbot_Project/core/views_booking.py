from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Doctor, Hospital, Appointment, CustomUser
from .forms import AppointmentForm

@login_required
def enhanced_book_appointment(request, doctor_id):
    """
    Enhanced view for booking an appointment with a doctor
    Ensures the doctor is properly associated with the appointment
    """
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.user = request.user
            
            # Find or create the CustomUser for this doctor
            try:
                doctor_user = CustomUser.objects.filter(email=doctor.email).first()
                if doctor_user:
                    appointment.doctor = doctor_user
            except:
                # If we can't find a matching user, leave doctor as None
                pass
            
            # Set hospital if available
            if doctor.hospital:
                try:
                    hospital = Hospital.objects.get(name=doctor.hospital)
                    appointment.hospital = hospital
                except Hospital.DoesNotExist:
                    # If hospital doesn't exist in the database, don't set it
                    pass
            
            appointment.status = 'pending'
            
            # Get the appointment time from the form
            appointment_time = request.POST.get('appointment_time')
            appointment_reason = request.POST.get('reason')
            appointment_notes = request.POST.get('notes')
            
            # Store additional information in the appointment object or session
            if appointment_time:
                # We could add a time field to the Appointment model
                # For now, we'll add it to the session
                request.session[f'appointment_{appointment.id}_time'] = appointment_time
                
            if appointment_reason:
                request.session[f'appointment_{appointment.id}_reason'] = appointment_reason
                
            if appointment_notes:
                request.session[f'appointment_{appointment.id}_notes'] = appointment_notes
            
            appointment.save()
            
            time_display = ""
            if appointment_time:
                # Convert 24-hour format to AM/PM
                hour = int(appointment_time.split(':')[0])
                minute = appointment_time.split(':')[1]
                am_pm = "AM" if hour < 12 else "PM"
                hour = hour if hour <= 12 else hour - 12
                time_display = f" at {hour}:{minute} {am_pm}"
            
            messages.success(request, f"Appointment with Dr. {doctor.name} scheduled successfully for {appointment.date}{time_display}. Status: Pending confirmation.")
            return redirect('appointments')
    else:
        form = AppointmentForm()
    
    context = {
        'form': form,
        'doctor': doctor,
    }
    return render(request, 'user/book_appointment.html', context)

@login_required
def enhanced_book_hospital_appointment(request, hospital_id):
    """
    Enhanced view for booking an appointment with a hospital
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
