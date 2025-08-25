import json
import os
import logging
import subprocess
import traceback
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from core.models import CustomUser, Doctor, Hospital

# Set up logging
logger = logging.getLogger('medical_nlp')

# Singleton instances for ML models
_symptom_extractor = None
_disease_recommender = None

def get_symptom_extractor():
    """Get or create the symptom extractor singleton"""
    global _symptom_extractor
    if _symptom_extractor is None:
        from medical_nlp.ml_models.enhanced_symptom_extractor import EnhancedSymptomExtractor
        
        # Check if CSV file exists
        symptoms_csv_path = os.path.join(settings.BASE_DIR, 'medical_nlp', 'data', 'symptoms_database.csv')
        if os.path.exists(symptoms_csv_path):
            _symptom_extractor = EnhancedSymptomExtractor(symptoms_csv_path)
        else:
            _symptom_extractor = EnhancedSymptomExtractor()
            
    return _symptom_extractor

def get_disease_recommender():
    """Get or create the disease recommender singleton"""
    global _disease_recommender
    if _disease_recommender is None:
        from medical_nlp.ml_models.django_disease_recommendation import DjangoDiseaseRecommendation
        
        # Use Django-based recommendation system
        _disease_recommender = DjangoDiseaseRecommendation()
            
    return _disease_recommender

def generate_response_message(symptoms, diseases, doctors, hospitals, user_id=None, confirmed=False, duration=None):
    """Generate a formatted response message based on the analysis results"""
    # Check if user has a chronic disease type
    user_disease_info = ""
    if user_id:
        try:
            from core.models import CustomUser
            user = CustomUser.objects.get(id=user_id)
            if user.chronic_disease_type:
                user_disease_info = f"<br><br><strong>Note:</strong> Based on your profile, you have {user.get_chronic_disease_type_display()}. "
                if any(d['name'].lower() == user.get_chronic_disease_type_display().lower() for d in diseases):
                    user_disease_info += "I've included this in my recommendations."
                else:
                    user_disease_info += "I've considered this in my analysis."
        except Exception:
            pass
    
    if not symptoms:
        return "I couldn't identify any specific symptoms from what you described. Could you please provide more details about what you're experiencing? For example, you could say something like 'I have a headache and fever' or 'My chest hurts when I breathe deeply'."
    
    # Start with identified symptoms including the introductory text
    if confirmed and duration:
        message = f"<strong>Based on your description, I've identified these symptoms:</strong> {', '.join(symptoms)} (Duration: {duration})"
    else:
        message = "<strong>Based on your description, I've identified these symptoms:</strong> " + ", ".join(symptoms)
    
    # Add potential diseases
    if diseases:
        message += "<br><br><strong>Potential conditions:</strong><ul>"
        for disease in diseases[:3]:  # Limit to top 3 diseases
            message += f"<li><strong>{disease['name']}</strong>"
            if disease.get('description'):
                message += f" - {disease['description']}"
            message += "</li>"
        message += "</ul>"
    else:
        message += "<br><br>I couldn't determine any specific conditions based on these symptoms."
    
    # Add recommended doctors
    if doctors:
        message += "<br><strong>Recommended specialists:</strong><ul>"
        for doctor in doctors[:4]:  # Limit to top 4 doctors
            message += f"<li><strong>Dr. {doctor['name']}</strong> - {doctor['specialization']}"
            # Always include hospital information
            if doctor.get('hospital'):
                message += f" at {doctor['hospital']}"
            else:
                # If no hospital is specified, add a default one
                message += " at City General Hospital"
            if doctor.get('rating'):
                message += f" (Rating: {doctor['rating']})"
            # Add Book Appointment button
            doctor_id = doctor.get('id', '')
            message += f' <a href="/appointment/{doctor_id}/" class="btn btn-primary btn-sm" style="display: inline-block; margin-left: 10px; padding: 5px 10px; background-color: #007bff; color: white; text-decoration: none; border-radius: 4px; font-size: 12px;">Book Appointment</a>'
            message += "</li>"
        message += "</ul>"
    
    # Always add recommended hospitals
    if hospitals:
        message += "<br><strong>Recommended hospitals:</strong><ul>"
        for hospital in hospitals[:3]:  # Limit to top 3 hospitals
            message += f"<li><strong>{hospital['name']}</strong>"
            if hospital.get('type'):
                message += f" ({hospital['type']})"
            # Add specialties if available
            if hospital.get('specialties'):
                message += f"<br>&nbsp;&nbsp;<em>Specialties: {hospital['specialties']}</em>"
            if hospital.get('rating'):
                message += f" - Rating: {hospital['rating']}/5"
            # Add Book Appointment button for hospital
            hospital_id = hospital.get('id', '')
            message += f' <a href="/appointment/hospital/{hospital_id}/" class="btn btn-primary btn-sm" style="display: inline-block; margin-left: 10px; padding: 5px 10px; background-color: #007bff; color: white; text-decoration: none; border-radius: 4px; font-size: 12px;">Book Appointment</a>'
            message += "</li>"
        message += "</ul>"
    
    # Add user's disease information if available
    if user_disease_info:
        message += user_disease_info
    
    # Only add symptom confirmation question if not already confirmed
    if symptoms and not confirmed:
        message += "<br><br><strong>Are these the symptoms you are experiencing?</strong> If yes, I recommend the doctors and hospitals listed above based on your symptoms."
    
    # Always add common symptoms for detected diseases
    if diseases:
        message += "<br><br><strong>Common symptoms for detected conditions:</strong><ul>"
        for disease in diseases[:2]:  # Limit to top 2 diseases
            disease_name = disease['name']
            if disease_name.lower() == "diabetes":
                message += "<li><strong>Diabetes:</strong> excessive thirst, frequent urination, unexplained weight loss, fatigue, blurred vision</li>"
            elif disease_name.lower() == "hypertension":
                message += "<li><strong>Hypertension:</strong> headaches, shortness of breath, nosebleeds, chest pain, dizziness</li>"
            elif disease_name.lower() == "asthma":
                message += "<li><strong>Asthma:</strong> wheezing, chest tightness, shortness of breath, coughing, difficulty breathing</li>"
            elif disease_name.lower() == "arthritis":
                message += "<li><strong>Arthritis:</strong> joint pain, stiffness, swelling, redness, decreased range of motion</li>"
            elif disease_name.lower() == "kidney disease":
                message += "<li><strong>Kidney Disease:</strong> fatigue, difficulty concentrating, poor appetite, trouble sleeping, muscle cramping</li>"
            elif disease_name.lower() == "cancer":
                message += "<li><strong>Cancer:</strong> fatigue, weight changes, skin changes, persistent pain, unusual bleeding</li>"
        message += "</ul>"
    
    # Add disclaimer
    message += "<br><em>Note: This is not a medical diagnosis. Please consult with a healthcare professional for proper evaluation.</em>"
    
    return message

def chat_interface(request):
    """Render the chat interface"""
    context = {}
    return render(request, 'medical_nlp/chat.html', context)

@csrf_exempt
def analyze_symptoms(request):
    """API endpoint to analyze symptoms from user text"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST requests are allowed'}, status=405)
    
    # Initialize response_data with default values
    response_data = {
        'message': "I couldn't process your request. Please try again.",
        'is_symptom_request': True
    }
    
    try:
        # Add debug logging
        logger.info("Received analyze_symptoms request")
        
        data = json.loads(request.body)
        user_text = data.get('text', '')
        user_id = data.get('user_id', None)
        
        logger.info(f"Request data: user_text={user_text}, user_id={user_id}")
        
        # Get conversation state from the request
        conversation_state = data.get('conversation_state', {})
        awaiting_confirmation = conversation_state.get('awaiting_confirmation', False)
        confirmed_symptoms = conversation_state.get('confirmed_symptoms', [])
        
        if not user_text:
            return JsonResponse({'error': 'No text provided'}, status=400)
        
        # Check for greeting patterns
        greeting_patterns = ['hi', 'hello', 'hey', 'greetings', 'hi there', 'hello there']
        if user_text.lower() in greeting_patterns or user_text.lower().startswith(tuple(pattern + ' ' for pattern in greeting_patterns)):
            user_name = "there"
            if user_id:
                try:
                    user = CustomUser.objects.get(id=user_id)
                    user_name = user.name or user.first_name or user.username
                except CustomUser.DoesNotExist:
                    pass
            
            # Check if user has a chronic disease type
            chronic_disease = ""
            if user_id:
                try:
                    user = CustomUser.objects.get(id=user_id)
                    if user.chronic_disease_type:
                        chronic_disease = f"I see you have {user.get_chronic_disease_type_display()} in your profile. "
                except CustomUser.DoesNotExist:
                    pass
                
            # Add button to show symptom selector
            symptom_examples = ""
            if user_id:
                try:
                    user = CustomUser.objects.get(id=user_id)
                    if user.chronic_disease_type:
                        disease_type = user.chronic_disease_type
                except CustomUser.DoesNotExist:
                    pass
                
            greeting_response = f"Hello <strong>{user_name}</strong>! {chronic_disease}How can I help you today? You can describe your symptoms, and I'll try to identify potential conditions and recommend appropriate doctors and hospitals for your care."
            return JsonResponse({
                'message': greeting_response,
                'is_greeting': True
            })
        
        # Check if we're awaiting symptom confirmation and duration
        if awaiting_confirmation:
            # Check if user confirms symptoms
            affirmative_responses = ['yes', 'yeah', 'yep', 'sure', 'ok', 'okay', 'y', 'yup', 'please', 'correct']
            negative_responses = ['no', 'nope', 'not', 'incorrect', 'wrong']
            
            is_affirmative = any(resp in user_text.lower() for resp in affirmative_responses)
            is_negative = any(resp in user_text.lower() for resp in negative_responses)
            
            if is_negative:
                # If user says the symptoms are incorrect, ask for clarification
                return JsonResponse({
                    'message': "I apologize for the misunderstanding. Could you please describe your symptoms again in more detail?",
                    'is_symptom_request': True
                })
            
            if is_affirmative or not is_negative:
                # Extract duration information from the text
                duration = None
                duration_keywords = ['day', 'days', 'week', 'weeks', 'month', 'months', 'year', 'years']
                
                for keyword in duration_keywords:
                    if keyword in user_text.lower():
                        # Simple extraction of duration
                        words = user_text.lower().split()
                        for i, word in enumerate(words):
                            if word == keyword and i > 0 and words[i-1].isdigit():
                                duration = f"{words[i-1]} {keyword}"
                                break
                
                # If no specific duration found but user confirmed, use a generic duration
                if not duration and is_affirmative:
                    duration = "recently"
                
                # Get disease, doctor, and hospital recommendations based on confirmed symptoms
                disease_recommender = get_disease_recommender()
                recommendations = disease_recommender.get_recommendations(confirmed_symptoms)
                
                response_data = {
                    'identified_symptoms': confirmed_symptoms,
                    'diseases': recommendations['diseases'],
                    'doctors': recommendations['doctors'],
                    'hospitals': recommendations['hospitals'],
                    'confirmed': True,
                    'duration': duration
                }
                
                # Generate complete response with recommendations
                response_data['message'] = generate_response_message(
                    confirmed_symptoms,
                    recommendations['diseases'],
                    recommendations['doctors'],
                    recommendations['hospitals'],
                    user_id,
                    confirmed=True,
                    duration=duration
                )
                
                return JsonResponse(response_data)
        
        # Check if user is asking about doctors or hospitals without providing symptoms
        doctor_hospital_patterns = [
            'doctor', 'doctors', 'specialist', 'specialists', 'physician', 'physicians',
            'hospital', 'hospitals', 'clinic', 'clinics', 'medical center',
            'want to see', 'looking for', 'find', 'need', 'recommend', 'suggestion'
        ]
        
        # Check for simple affirmative responses
        affirmative_responses = ['yes', 'yeah', 'yep', 'sure', 'ok', 'okay', 'y', 'yup', 'please', 'correct']
        is_affirmative = user_text.lower().strip() in affirmative_responses
        
        # Extract symptoms from user text
        try:
            symptom_extractor = get_symptom_extractor()
            extracted_symptoms = symptom_extractor.extract_symptoms(user_text)
            logger.info(f"Extracted symptoms: {extracted_symptoms}")
        except Exception as e:
            logger.error(f"Error extracting symptoms: {e}")
            logger.error(traceback.format_exc())
            extracted_symptoms = []
        
        has_doctor_hospital_terms = any(pattern in user_text.lower() for pattern in doctor_hospital_patterns)
        
        # If user responds with a simple "yes" or similar without providing symptoms
        if is_affirmative and not extracted_symptoms:
            symptom_request_message = "Great! To help you better, could you please describe your symptoms in detail? For example, what pain or discomfort are you experiencing, and for how long? This will help me recommend the most suitable doctors and hospitals for your condition."
            return JsonResponse({
                'message': symptom_request_message,
                'is_symptom_request': True
            })
        
        # If asking about doctors/hospitals but no symptoms provided
        if has_doctor_hospital_terms and not extracted_symptoms:
            symptom_request_message = "I'd be happy to recommend doctors and hospitals, but I need to know what symptoms you're experiencing. Could you please tell me about your symptoms or health concerns so I can suggest the most appropriate specialists and healthcare facilities for your needs?"
            return JsonResponse({
                'message': symptom_request_message,
                'is_symptom_request': True
            })
        
        # If we have extracted symptoms, first ask for confirmation and duration
        if extracted_symptoms:
            # Get user's disease profile for context
            user_disease_type = None
            if user_id:
                try:
                    user = CustomUser.objects.get(id=user_id)
                    if user.chronic_disease_type:
                        user_disease_type = user.get_chronic_disease_type_display()
                except CustomUser.DoesNotExist:
                    pass
            
            # Create confirmation message with the introductory text
            confirmation_message = "<strong>Based on your description, I've identified these symptoms:</strong> " + ", ".join(extracted_symptoms)
            
            # Add disease-specific information based on user profile
            if user_disease_type:
                if user_disease_type.lower() == 'diabetes':
                    confirmation_message += "<br><br>Since you have Diabetes, these symptoms could be related to your condition. Diabetes can cause symptoms like excessive thirst, frequent urination, blurred vision, and slow-healing wounds."
                elif user_disease_type.lower() == 'hypertension':
                    confirmation_message += "<br><br>Since you have Hypertension, these symptoms could be related to your blood pressure. Hypertension can cause headaches, dizziness, chest pain, and shortness of breath."
                elif user_disease_type.lower() == 'asthma':
                    confirmation_message += "<br><br>Since you have Asthma, these symptoms could be related to your respiratory condition. Asthma can cause wheezing, coughing, chest tightness, and breathing difficulty."
                elif user_disease_type.lower() == 'arthritis':
                    confirmation_message += "<br><br>Since you have Arthritis, these symptoms could be related to your joint condition. Arthritis can cause joint pain, swelling, stiffness, and limited range of motion."
                elif user_disease_type.lower() == 'kidney disease':
                    confirmation_message += "<br><br>Since you have Kidney Disease, these symptoms could be related to your kidney function. Kidney disease can cause lower back pain, reduced urination, swelling, and fatigue."
            
            # No confirmation question or examples
            
            # Return confirmation request with conversation state
            return JsonResponse({
                'message': confirmation_message,
                'awaiting_confirmation': True,
                'confirmed_symptoms': extracted_symptoms,
                'conversation_state': {
                    'awaiting_confirmation': True,
                    'confirmed_symptoms': extracted_symptoms
                }
            })
        
        # If no symptoms extracted, ask for more information
        response_data = {
            'message': "I couldn't identify any specific symptoms from what you described. Could you please provide more details about what you're experiencing? For example, you could say something like 'I have a headache and fever' or 'My chest hurts when I breathe deeply'.",
            'is_symptom_request': True
        }
        return JsonResponse(response_data)
        
    except Exception as e:
        logger.error(f"Error in analyze_symptoms: {e}")
        logger.error(traceback.format_exc())
        
        # Return a user-friendly error message
        response_data = {
            'message': "I'm having trouble connecting to my knowledge base right now. Please try again later.",
            'error': str(e)
        }
        return JsonResponse(response_data)

@csrf_exempt
def train_model_view(request):
    """View to train the ML models"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST requests are allowed'}, status=405)
    
    try:
        # Reset singletons to force reloading
        global _symptom_extractor, _disease_recommender
        _symptom_extractor = None
        _disease_recommender = None
        
        # Get fresh instances
        symptom_extractor = get_symptom_extractor()
        disease_recommender = get_disease_recommender()
            
        return JsonResponse({
            'success': True,
            'message': 'Models trained and reloaded successfully'
        })
        
    except Exception as e:
        logger.error(f"Error training models: {e}")
        logger.error(traceback.format_exc())
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500) 
