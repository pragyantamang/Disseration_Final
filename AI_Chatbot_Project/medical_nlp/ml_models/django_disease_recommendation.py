import os
import sys
import django
from collections import defaultdict
import logging

# Setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI_Chatbot_Project.settings')
django.setup()

from core.models import Doctor, Hospital, Specialty, CHRONIC_DISEASE_CHOICES

# Set up logging
logger = logging.getLogger('medical_nlp')

class DjangoDiseaseRecommendation:
    def __init__(self):
        """Initialize the Django-based disease recommendation system"""
        
        # Disease information mapped to specializations and specialist types
        self.disease_info = {
            'diabetes': {
                'name': 'Diabetes',
                'description': 'A metabolic disease that causes high blood sugar.',
                'specialist_type': 'Endocrinologist',
                'specializations': ['diabetes'],
                'hospital_specialties': ['Diabetes', 'Endocrinology']  # Matching DB specialty names
            },
            'hypertension': {
                'name': 'Hypertension', 
                'description': 'High blood pressure that can lead to serious health problems.',
                'specialist_type': 'Cardiologist',
                'specializations': ['hypertension', 'cardiology'],
                'hospital_specialties': ['Hypertension', 'Cardiology']
            },
            'asthma': {
                'name': 'Asthma',
                'description': 'A condition that affects the airways and causes breathing difficulty.',
                'specialist_type': 'Pulmonologist', 
                'specializations': ['asthma', 'pulmonology'],
                'hospital_specialties': ['Asthma', 'Pulmonology']
            },
            'arthritis': {
                'name': 'Arthritis',
                'description': 'Inflammation of one or more joints causing pain and stiffness.',
                'specialist_type': 'Rheumatologist',
                'specializations': ['arthritis', 'rheumatology'],
                'hospital_specialties': ['Arthritis', 'Rheumatology']
            },
            'kidney': {
                'name': 'Kidney Disease',
                'description': 'Damage to the kidneys that affects their ability to filter blood.',
                'specialist_type': 'Nephrologist',
                'specializations': ['kidney', 'nephrology'],
                'hospital_specialties': ['Kidney Disease', 'Nephrology']
            },
            'cancer': {
                'name': 'Cancer',
                'description': 'A disease in which abnormal cells divide uncontrollably.',
                'specialist_type': 'Oncologist',
                'specializations': ['cancer', 'oncology'],
                'hospital_specialties': ['Cancer', 'Oncology']
            }
        }
        
        # Symptom to disease mappings with weights
        self.disease_symptoms = {
            'diabetes': [
                ('excessive thirst', 1.5), ('frequent urination', 1.5), 
                ('blurred vision', 1.2), ('slow healing', 1.1), 
                ('tingling', 1.0), ('weakness', 0.9), 
                ('excessive hunger', 1.1), ('fatigue', 0.8)
            ],
            'hypertension': [
                ('headache', 1.2), ('chest pain', 1.4), 
                ('shortness of breath', 1.0), ('dizziness', 1.1),
                ('nosebleeds', 0.9)
            ],
            'asthma': [
                ('wheezing', 1.5), ('chest tightness', 1.3), 
                ('breathing difficulty', 1.4), ('night breathing problems', 1.2),
                ('cough', 1.0), ('shortness of breath', 1.2)
            ],
            'arthritis': [
                ('joint pain', 1.5), ('joint swelling', 1.3), 
                ('morning stiffness', 1.2), ('limited mobility', 1.1),
                ('knee pain', 1.2), ('finger stiffness', 1.0)
            ],
            'kidney': [
                ('lower back pain', 1.3), ('ankle swelling', 1.2), 
                ('reduced urination', 1.4), ('confusion', 1.0),
                ('blood in urine', 1.5), ('loss of appetite', 0.9),
                ('kidney pain', 1.5), ('fatigue', 0.7)
            ],
            'cancer': [
                ('unexplained weight loss', 1.4), ('unusual lump', 1.5), 
                ('persistent pain', 1.2), ('night sweats', 1.1),
                ('skin changes', 1.3), ('weight loss', 1.2),
                ('fatigue', 0.9)
            ]
        }
        
        logger.info("DjangoDiseaseRecommendation initialized with Django models")
    
    def _calculate_disease_scores(self, symptoms):
        """Calculate scores for each disease based on the symptoms"""
        disease_scores = {}
        
        # Handle direct disease mentions first
        symptom_text = ' '.join(symptoms).lower()
        for disease_key, disease_data in self.disease_info.items():
            if disease_data['name'].lower() in symptom_text or disease_key in symptom_text:
                disease_scores[disease_key] = 10.0  # High score for direct mentions
                continue
        
        # Calculate scores based on symptom matches
        for disease_key, disease_symptoms in self.disease_symptoms.items():
            if disease_key in disease_scores:
                continue  # Skip if already scored via direct mention
                
            score = 0
            matched_symptoms = []
            
            for disease_symptom, weight in disease_symptoms:
                if disease_symptom.lower() in [s.lower() for s in symptoms]:
                    score += weight
                    matched_symptoms.append(disease_symptom)
            
            # Only include diseases with at least one matching symptom
            if matched_symptoms:
                # Boost score based on match ratio
                match_ratio = len(matched_symptoms) / len(disease_symptoms)
                disease_scores[disease_key] = score * (1 + match_ratio)
        
        return disease_scores
    
    def _get_doctors_from_django(self, disease_keys):
        """Get doctors from Django models based on disease specializations"""
        try:
            # Get all relevant specializations
            all_specializations = []
            for disease_key in disease_keys:
                if disease_key in self.disease_info:
                    all_specializations.extend(self.disease_info[disease_key]['specializations'])
            
            # Query doctors from Django models
            doctors_qs = Doctor.objects.all()
            
            # Filter by specialization if we have disease matches
            if all_specializations:
                # Filter doctors whose specialization matches any of our disease keys
                doctors_qs = doctors_qs.filter(specialization__in=disease_keys)
            
            # Convert to list of dictionaries
            doctors = []
            # Sort by average rating (highest first) and take top 10
            doctors_list = list(doctors_qs)
            doctors_list.sort(key=lambda x: x.average_rating, reverse=True)
            for doctor in doctors_list[:10]:
                doctors.append({
                    'id': doctor.id,
                    'name': doctor.name,
                    'specialization': doctor.get_specialization_display(),
                    'specialization_key': doctor.specialization,
                    'hospital': doctor.hospital,
                    'hospital_type': doctor.get_hospital_type_display(),
                    'rating': doctor.average_rating,
                    'phone': doctor.phone,
                    'email': doctor.email,
                    'education': doctor.education_certifications,
                    'experience': doctor.work_experience,
                    'photo_url': doctor.photo.url if doctor.photo else None
                })
            
            logger.info(f"Retrieved {len(doctors)} doctors from Django models")
            return doctors
            
        except Exception as e:
            logger.error(f"Error getting doctors from Django: {e}")
            return []
    
    def _get_hospitals_from_django(self, disease_keys):
        """Get hospitals from Django models based on disease specializations"""
        try:
            # Get specialty names we're looking for from the database
            specialty_names = []
            for disease_key in disease_keys:
                if disease_key in self.disease_info:
                    # Use the hospital_specialties that match database names exactly
                    specialty_names.extend(self.disease_info[disease_key]['hospital_specialties'])
            
            logger.info(f"Looking for hospitals with specialties: {specialty_names}")
            
            # Query hospitals from Django models
            hospitals_qs = Hospital.objects.none()  # Start with empty queryset
            
            # Filter by specialties if we have matches
            if specialty_names:
                from django.db.models import Q
                specialty_query = Q()
                
                # Create OR conditions for all specialty names
                for specialty_name in specialty_names:
                    specialty_query |= Q(specialties__name__iexact=specialty_name)
                
                hospitals_qs = Hospital.objects.filter(specialty_query).distinct()
                logger.info(f"Found {hospitals_qs.count()} hospitals with specific specialties")
            
            # Convert to list of dictionaries
            hospitals = []
            # Sort by average rating (highest first) and take top 10
            hospitals_list = list(hospitals_qs)
            hospitals_list.sort(key=lambda x: x.average_rating, reverse=True)
            for hospital in hospitals_list[:10]:
                # Get specialty names
                specialty_list = [spec.name for spec in hospital.specialties.all()]
                
                hospitals.append({
                    'id': hospital.id,
                    'name': hospital.name,
                    'type': hospital.get_type_display(),
                    'rating': hospital.average_rating,
                    'phone': hospital.phone,
                    'email': hospital.email,
                    'address': hospital.address,
                    'specialties': ', '.join(specialty_list),
                    'photo_url': hospital.photo.url if hospital.photo else None
                })
            
            # If no hospitals found through specific specialties, get hospitals with general specialties
            if not hospitals and disease_keys:
                logger.info("No specific specialty hospitals found, trying broader search")
                # Try broader specialty matching
                general_query = Q()
                for disease_key in disease_keys:
                    if disease_key in self.disease_info:
                        disease_name = self.disease_info[disease_key]['name']
                        general_query |= Q(specialties__name__icontains=disease_name)
                
                hospitals_qs = Hospital.objects.filter(general_query).distinct()
                logger.info(f"Found {hospitals_qs.count()} hospitals with broader specialty search")
                
                # Sort by average rating (highest first) and take top 8
                hospitals_list = list(hospitals_qs)
                hospitals_list.sort(key=lambda x: x.average_rating, reverse=True)
                for hospital in hospitals_list[:8]:
                    specialty_list = [spec.name for spec in hospital.specialties.all()]
                    hospitals.append({
                        'id': hospital.id,
                        'name': hospital.name,
                        'type': hospital.get_type_display(),
                        'rating': hospital.average_rating,
                        'phone': hospital.phone,
                        'email': hospital.email,
                        'address': hospital.address,
                        'specialties': ', '.join(specialty_list),
                        'photo_url': hospital.photo.url if hospital.photo else None
                    })
            
            # Final fallback: get top-rated hospitals if still no matches
            if not hospitals:
                logger.info("No specialty-matched hospitals found, getting top-rated hospitals")
                # Sort by average rating (highest first) and take top 5
                hospitals_list = list(Hospital.objects.all())
                hospitals_list.sort(key=lambda x: x.average_rating, reverse=True)
                for hospital in hospitals_list[:5]:
                    specialty_list = [spec.name for spec in hospital.specialties.all()]
                    hospitals.append({
                        'id': hospital.id,
                        'name': hospital.name,
                        'type': hospital.get_type_display(),
                        'rating': hospital.average_rating,
                        'phone': hospital.phone,
                        'email': hospital.email,
                        'address': hospital.address,
                        'specialties': ', '.join(specialty_list),
                        'photo_url': hospital.photo.url if hospital.photo else None
                    })
            
            logger.info(f"Retrieved {len(hospitals)} hospitals from Django models")
            return hospitals
            
        except Exception as e:
            logger.error(f"Error getting hospitals from Django: {e}")
            logger.error(f"Exception details: {str(e)}")
            # Fallback: get all hospitals if specialty filtering fails
            try:
                hospitals = []
                # Sort by average rating (highest first) and take top 5
                hospitals_list = list(Hospital.objects.all())
                hospitals_list.sort(key=lambda x: x.average_rating, reverse=True)
                for hospital in hospitals_list[:5]:
                    specialty_list = [spec.name for spec in hospital.specialties.all()]
                    hospitals.append({
                        'id': hospital.id,
                        'name': hospital.name,
                        'type': hospital.get_type_display(),
                        'rating': hospital.average_rating,
                        'phone': hospital.phone,
                        'email': hospital.email,
                        'address': hospital.address,
                        'specialties': ', '.join(specialty_list),
                        'photo_url': hospital.photo.url if hospital.photo else None
                    })
                logger.info(f"Fallback: retrieved {len(hospitals)} hospitals")
                return hospitals
            except Exception as e2:
                logger.error(f"Error getting any hospitals from Django: {e2}")
                return []
    
    def get_recommendations(self, symptoms):
        """Get disease, doctor, and hospital recommendations based on symptoms"""
        if not symptoms:
            # Even with no symptoms, return some hospitals
            hospitals = self._get_hospitals_from_django(['diabetes'])  # Default to diabetes
            return {'diseases': [], 'doctors': [], 'hospitals': hospitals[:3]}
        
        # Calculate disease scores
        disease_scores = self._calculate_disease_scores(symptoms)
        
        # Sort diseases by score (descending)
        sorted_diseases = sorted(disease_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Get top 3 diseases (or fewer if less than 3 matches)
        top_diseases = []
        disease_keys = []
        
        for disease_key, score in sorted_diseases[:3]:
            if disease_key in self.disease_info:
                disease_data = self.disease_info[disease_key].copy()
                disease_data['score'] = round(score, 2)
                disease_data['key'] = disease_key
                top_diseases.append(disease_data)
                disease_keys.append(disease_key)
        
        # If no disease keys found, default to diabetes for recommendations
        if not disease_keys:
            disease_keys = ['diabetes']
        
        # Get doctors and hospitals from Django models
        doctors = self._get_doctors_from_django(disease_keys)
        hospitals = self._get_hospitals_from_django(disease_keys)
        
        # Limit results
        doctors = doctors[:5]  # Top 5 doctors
        hospitals = hospitals[:3]  # Top 3 hospitals
        
        return {
            'diseases': top_diseases,
            'doctors': doctors,
            'hospitals': hospitals
        }
