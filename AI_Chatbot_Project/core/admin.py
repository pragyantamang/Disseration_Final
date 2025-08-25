from django.contrib import admin
from django.utils.html import format_html
from .models import CustomUser, Hospital, Appointment, Doctor, DoctorRating, HospitalRating, RatingVote

# Inline classes for ratings
class DoctorRatingInline(admin.TabularInline):
    model = DoctorRating
    extra = 0
    readonly_fields = ['user', 'rating', 'review', 'created_at']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False  # Prevent admin from adding ratings

class HospitalRatingInline(admin.TabularInline):
    model = HospitalRating
    extra = 0
    readonly_fields = ['user', 'rating', 'review', 'created_at']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False  # Prevent admin from adding ratings

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['email', 'name', 'is_doctor', 'is_patient', 'is_active', 'created_at']
    list_filter = ['is_doctor', 'is_patient', 'is_active', 'created_at']
    search_fields = ['email', 'name', 'username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'phone', 'email', 'get_average_rating', 'get_rating_count', 'created_at']
    list_filter = ['type', 'created_at']
    search_fields = ['name', 'email', 'address']
    readonly_fields = ['created_at', 'updated_at', 'get_average_rating', 'get_rating_count']
    filter_horizontal = ['specialties']
    inlines = [HospitalRatingInline]
    
    def get_average_rating(self, obj):
        """Display average rating with stars"""
        avg_rating = obj.average_rating
        if avg_rating > 0:
            stars = '★' * int(avg_rating) + '☆' * (5 - int(avg_rating))
            return format_html(
                '<span style="color: #f59e0b;">{}</span> <strong>{}</strong>',
                stars, avg_rating
            )
        return 'No ratings yet'
    get_average_rating.short_description = 'Average Rating'
    
    def get_rating_count(self, obj):
        """Display rating count"""
        count = obj.rating_count
        return f"{count} rating{'s' if count != 1 else ''}"
    get_rating_count.short_description = 'Total Ratings'

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'doctor', 'hospital', 'date', 'status']
    list_filter = ['status', 'date']
    search_fields = ['user__email', 'doctor__name', 'hospital__name']

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialization', 'hospital', 'email', 'phone', 'get_average_rating', 'get_rating_count', 'created_at']
    list_filter = ['specialization', 'hospital_type', 'created_at']
    search_fields = ['name', 'email', 'hospital']
    readonly_fields = ['created_at', 'updated_at', 'get_average_rating', 'get_rating_count']
    inlines = [DoctorRatingInline]
    
    def get_average_rating(self, obj):
        """Display average rating with stars"""
        avg_rating = obj.average_rating
        if avg_rating > 0:
            stars = '★' * int(avg_rating) + '☆' * (5 - int(avg_rating))
            return format_html(
                '<span style="color: #f59e0b;">{}</span> <strong>{}</strong>',
                stars, avg_rating
            )
        return 'No ratings yet'
    get_average_rating.short_description = 'Average Rating'
    
    def get_rating_count(self, obj):
        """Display rating count"""
        count = obj.rating_count
        return f"{count} rating{'s' if count != 1 else ''}"
    get_rating_count.short_description = 'Total Ratings'

@admin.register(DoctorRating)
class DoctorRatingAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'user', 'get_rating_stars', 'created_at', 'has_review']
    list_filter = ['rating', 'created_at', 'doctor__specialization']
    search_fields = ['doctor__name', 'user__email', 'user__name', 'review']
    readonly_fields = ['doctor', 'user', 'rating', 'review', 'created_at']
    list_per_page = 20
    
    def get_rating_stars(self, obj):
        """Display rating as stars"""
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #f59e0b;">{}</span> <strong>{}</strong>',
            stars, obj.rating
        )
    get_rating_stars.short_description = 'Rating'
    
    def has_review(self, obj):
        """Show if rating has a review"""
        return bool(obj.review)
    has_review.boolean = True
    has_review.short_description = 'Has Review'
    
    def has_add_permission(self, request):
        return False  # Prevent admin from adding ratings
    
    def has_change_permission(self, request, obj=None):
        return False  # Prevent admin from changing ratings
    
    def has_delete_permission(self, request, obj=None):
        return False  # Prevent admin from deleting ratings

@admin.register(HospitalRating)
class HospitalRatingAdmin(admin.ModelAdmin):
    list_display = ['hospital', 'user', 'get_rating_stars', 'created_at', 'has_review']
    list_filter = ['rating', 'created_at', 'hospital__type']
    search_fields = ['hospital__name', 'user__email', 'user__name', 'review']
    readonly_fields = ['hospital', 'user', 'rating', 'review', 'created_at']
    list_per_page = 20
    
    def get_rating_stars(self, obj):
        """Display rating as stars"""
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #f59e0b;">{}</span> <strong>{}</strong>',
            stars, obj.rating
        )
    get_rating_stars.short_description = 'Rating'
    
    def has_review(self, obj):
        """Show if rating has a review"""
        return bool(obj.review)
    has_review.boolean = True
    has_review.short_description = 'Has Review'
    
    def has_add_permission(self, request):
        return False  # Prevent admin from adding ratings
    
    def has_change_permission(self, request, obj=None):
        return False  # Prevent admin from changing ratings
    
    def has_delete_permission(self, request, obj=None):
        return False  # Prevent admin from deleting ratings

@admin.register(RatingVote)
class RatingVoteAdmin(admin.ModelAdmin):
    list_display = ['get_rating_type', 'user', 'vote_type', 'created_at']
    list_filter = ['vote_type', 'created_at']
    search_fields = ['user__name', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20
    
    def get_rating_type(self, obj):
        """Display which type of rating this vote is for"""
        if obj.doctor_rating:
            return f"Dr. {obj.doctor_rating.doctor.name}"
        elif obj.hospital_rating:
            return f"{obj.hospital_rating.hospital.name}"
        return "Unknown"
    get_rating_type.short_description = 'Rating For'
    
    def has_add_permission(self, request):
        return False  # Prevent admin from adding votes manually
        
    def has_change_permission(self, request, obj=None):
        return False  # Prevent admin from changing votes
        
    def has_delete_permission(self, request, obj=None):
        return False  # Prevent admin from deleting votes
