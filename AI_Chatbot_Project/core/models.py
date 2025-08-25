from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

CHRONIC_DISEASE_CHOICES = [
    ('diabetes', 'Diabetes'),
    ('hypertension', 'Hypertension'),
    ('asthma', 'Asthma'),
    ('arthritis', 'Arthritis'),
    ('kidney', 'Kidney Disease'),
    ('cancer', 'Cancer'),
]

HOSPITAL_TYPE_CHOICES = [
    ('government', 'Government'),
    ('private', 'Private'),
]

BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
]

APPOINTMENT_STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('approved', 'Approved'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]

class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)
    gender = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')])
    chronic_disease_type = models.CharField(max_length=20, choices=CHRONIC_DISEASE_CHOICES, blank=True, null=True)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    is_doctor = models.BooleanField(default=False)
    is_patient = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)   # Added timestamp
    updated_at = models.DateTimeField(auto_now=True)       # Added timestamp

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email

class Hospital(models.Model):
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=HOSPITAL_TYPE_CHOICES, default='private')
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    address = models.TextField()
    specialties = models.ManyToManyField(Specialty, related_name='hospitals')
    photo = models.ImageField(upload_to='hospital_photos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)  # Added timestamp
    updated_at = models.DateTimeField(auto_now=True)      # Added timestamp

    def __str__(self):
        return self.name

    @property
    def average_rating(self):
        """Calculate average rating from user ratings"""
        from django.db.models import Avg
        avg = self.ratings.aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0.0

    @property
    def rating_count(self):
        """Get total number of ratings"""
        return self.ratings.count()


class Appointment(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='patient_appointments')
    doctor = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='doctor_appointments')
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=APPOINTMENT_STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Appointment with {self.doctor} on {self.date}"

class DoctorProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True)
    specialization = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50)

    def __str__(self):
        return f"Dr. {self.user.name}"

class Doctor(models.Model):
    name = models.CharField(max_length=100)
    specialization = models.CharField(
        max_length=50,
        choices=CHRONIC_DISEASE_CHOICES
    )
    education_certifications = models.TextField(
        help_text="List degrees, courses, or certifications."
    )
    work_experience = models.TextField(
        help_text="Describe work experience including roles and years."
    )
    phone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    photo = models.ImageField(upload_to='doctor_photos/', null=True, blank=True)
    hospital = models.CharField(max_length=200)
    hospital_type = models.CharField(
        max_length=20,
        choices=HOSPITAL_TYPE_CHOICES,
        default='private')
    created_at = models.DateTimeField(auto_now_add=True)  # Added timestamp
    updated_at = models.DateTimeField(auto_now=True) 
    

    def __str__(self):
        return f"Dr. {self.name} - {self.get_specialization_display()}"

    @property
    def average_rating(self):
        """Calculate average rating from user ratings"""
        from django.db.models import Avg
        avg = self.ratings.aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0.0

    @property
    def rating_count(self):
        """Get total number of ratings"""
        return self.ratings.count()

class DoctorRating(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    review = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('doctor', 'user')

    @property
    def likes_count(self):
        """Count of likes for this rating"""
        return self.votes.filter(vote_type='like').count()
    
    @property
    def dislikes_count(self):
        """Count of dislikes for this rating"""
        return self.votes.filter(vote_type='dislike').count()
    
    def get_user_vote(self, user):
        """Get the vote type for a specific user, or None if no vote"""
        if not user.is_authenticated:
            return None
        try:
            vote = self.votes.get(user=user)
            return vote.vote_type
        except RatingVote.DoesNotExist:
            return None

    def __str__(self):
        return f"{self.user} rated Dr. {self.doctor.name} as {self.rating}"

class HospitalRating(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    review = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('hospital', 'user')

    @property
    def likes_count(self):
        """Count of likes for this rating"""
        return self.votes.filter(vote_type='like').count()
    
    @property
    def dislikes_count(self):
        """Count of dislikes for this rating"""
        return self.votes.filter(vote_type='dislike').count()
    
    def get_user_vote(self, user):
        """Get the vote type for a specific user, or None if no vote"""
        if not user.is_authenticated:
            return None
        try:
            vote = self.votes.get(user=user)
            return vote.vote_type
        except RatingVote.DoesNotExist:
            return None

    def __str__(self):
        return f"{self.user} rated {self.hospital.name} as {self.rating}"

class RatingVote(models.Model):
    """Model to track likes and dislikes on doctor ratings"""
    VOTE_CHOICES = [
        ('like', 'Like'),
        ('dislike', 'Dislike'),
    ]
    
    doctor_rating = models.ForeignKey(DoctorRating, on_delete=models.CASCADE, related_name='votes', null=True, blank=True)
    hospital_rating = models.ForeignKey(HospitalRating, on_delete=models.CASCADE, related_name='votes', null=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    vote_type = models.CharField(max_length=10, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = [
            ('doctor_rating', 'user'),
            ('hospital_rating', 'user'),
        ]
        indexes = [
            models.Index(fields=['doctor_rating', 'vote_type']),
            models.Index(fields=['hospital_rating', 'vote_type']),
        ]
    
    def __str__(self):
        if self.doctor_rating:
            return f"{self.user} {self.vote_type}d Dr. {self.doctor_rating.doctor.name}'s review"
        elif self.hospital_rating:
            return f"{self.user} {self.vote_type}d {self.hospital_rating.hospital.name}'s review"
        return f"{self.user} - {self.vote_type}"
