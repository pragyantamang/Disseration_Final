# core/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import CustomUser, Appointment
from django.contrib.auth.forms import UserChangeForm
from .models import Doctor, DoctorRating, HospitalRating
from django.db.models import Avg
from .models import Hospital

CHRONIC_DISEASE_CHOICES = [
    ('diabetes', 'Diabetes'),
    ('hypertension', 'Hypertension'),
    ('asthma', 'Asthma'),
    ('arthritis', 'Arthritis'),
    ('kidney', 'Kidney Disease'),
    ('cancer', 'Cancer'),
]

BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
]

class LoginForm(forms.Form):
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'})
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter your password'})
    )

class RegisterForm(UserCreationForm):
    name = forms.CharField(label="Full Name", min_length=2, max_length=100)
    email = forms.EmailField()
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={'id': 'password1'}),
        help_text="Must be at least 8 characters long, include 1 uppercase, 1 number, and a special character."
    )
    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={'id': 'password2'})
    )
    gender = forms.ChoiceField(choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')])
    chronic_disease_type = forms.ChoiceField(
        choices=[('', 'Select Disease Type')] + CHRONIC_DISEASE_CHOICES,
        label="Select Disease Type",
        required=False
    )
    blood_group = forms.ChoiceField(choices=BLOOD_GROUP_CHOICES)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    profile_photo = forms.ImageField(required=True)
    phone_number = forms.CharField(label="Phone Number", max_length=15, required=True)

    class Meta:
        model = CustomUser
        fields = ["name", "email", "password1", "password2", "gender",
                  "chronic_disease_type", "blood_group", "date_of_birth",
                  "profile_photo", "phone_number"]

    def clean_password1(self):
        password = self.cleaned_data.get('password1')

        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters.")

        if not any(char.isupper() for char in password):
            raise ValidationError("Password must contain at least one uppercase letter.")

        if not any(char.isdigit() or not char.isalnum() for char in password):
            raise ValidationError("Password must contain at least one number or special character.")

        return password

    def save(self, commit=True):
        user = super(RegisterForm, self).save(commit=False)
        user.username = self.cleaned_data["email"]
        user.phone_number = self.cleaned_data["phone_number"]
        
        # Store the selected disease type
        user.chronic_disease_type = self.cleaned_data.get('chronic_disease_type')

        # Only save if all validations passed
        if commit:
            user.save()
        return user
    
class ProfileForm(forms.ModelForm):
    blood_group = forms.ChoiceField(choices=BLOOD_GROUP_CHOICES, label="Blood Group")
    chronic_disease_type = forms.ChoiceField(
        choices=CHRONIC_DISEASE_CHOICES,
        label="Chronic Disease Type"
    )
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    profile_photo = forms.ImageField(required=False)

    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'gender',
            'blood_group',
            'chronic_disease_type',
            'date_of_birth',
            'profile_photo'
        ]
        
class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ['name', 'email', 'phone_number', 'is_patient', 'is_active']
        
class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = '__all__'
        
class HospitalForm(forms.ModelForm):
    class Meta:
        model = Hospital
        fields = ['name', 'type', 'phone', 'email', 'address', 'specialties', 'photo']
        widgets = {
            'specialties': forms.CheckboxSelectMultiple()
        }

class AppointmentForm(forms.ModelForm):
    REASON_CHOICES = [
        ('consultation', 'General Consultation'),
        ('followup', 'Follow-up Visit'),
        ('checkup', 'Regular Check-up'),
        ('emergency', 'Urgent Care')
    ]
    
    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date', 
            'min': forms.DateInput.format_value(forms.DateInput(), 'YYYY-MM-DD'),
            'class': 'form-control'
        }),
        help_text="Select a date for your appointment"
    )
    
    appointment_time = forms.CharField(
        required=False,
        widget=forms.HiddenInput()
    )
    
    reason = forms.ChoiceField(
        choices=REASON_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Any specific concerns or information for the doctor...'
        })
    )
    
    class Meta:
        model = Appointment
        fields = ['date']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add any additional customization here

# User Rating Forms
class DoctorRatingForm(forms.ModelForm):
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'), 
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]
    
    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'star-rating'}),
        label="How would you rate this doctor?"
    )
    
    review = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Share your experience with this doctor (optional)',
            'maxlength': 500
        }),
        required=False,
        max_length=500,
        label="Review (Optional)"
    )
    
    class Meta:
        model = DoctorRating
        fields = ['rating', 'review']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make rating field required
        self.fields['rating'].required = True

class HospitalRatingForm(forms.ModelForm):
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'), 
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]
    
    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'star-rating'}),
        label="How would you rate this hospital?"
    )
    
    review = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Share your experience with this hospital (optional)',
            'maxlength': 500
        }),
        required=False,
        max_length=500,
        label="Review (Optional)"
    )
    
    class Meta:
        model = HospitalRating
        fields = ['rating', 'review']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make rating field required
        self.fields['rating'].required = True