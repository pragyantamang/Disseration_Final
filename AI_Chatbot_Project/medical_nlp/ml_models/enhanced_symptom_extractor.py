import os
import re
import csv
import string
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import logging

# Set up logging
logger = logging.getLogger('medical_nlp')

# Define a set of English stopwords
ENGLISH_STOP_WORDS = set([
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", 
    "you've", "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 
    'him', 'his', 'himself', 'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 
    'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 
    'who', 'whom', 'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 
    'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 
    'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 
    'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 
    'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 
    'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 
    'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 
    'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 
    'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 
    'can', 'will', 'just', 'don', "don't", 'should', "should've", 'now', 'd', 'll', 
    'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't", 'didn', 
    "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', 
    "haven't", 'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't", 
    'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't", 
    'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"
])

# Simple tokenizer function to replace NLTK's word_tokenize
def simple_tokenize(text):
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    # Split on whitespace
    return text.lower().split()

class EnhancedSymptomExtractor:
    def __init__(self, symptoms_csv_path=None):
        # Use hardcoded stop words instead of nltk.corpus.stopwords
        self.stop_words = ENGLISH_STOP_WORDS
        self.vectorizer = TfidfVectorizer()
        
        # Default symptoms if no CSV provided
        self.symptoms = [
            # Basic symptoms
            "fever", "cough", "headache", "fatigue", "nausea", "vomiting", 
            "diarrhea", "sore throat", "runny nose", "muscle pain", "rash",
            "abdominal pain", "weight gain", "difficulty swallowing", 
            "high blood pressure", "low blood pressure", "high blood sugar", "low blood sugar",
            "hearing loss", "numbness", "tremors", "memory loss", "anxiety", 
            "depression", "insomnia", "blood in stool", "kidney pain", "liver pain", 
            "jaundice", "itching", "sweating", "chills", "fainting", "seizures", "paralysis",
            
            # Diabetes symptoms
            "excessive thirst", "frequent urination", "blurred vision", "slow healing", 
            "tingling", "weakness", "excessive hunger",
            
            # Hypertension symptoms  
            "chest pain", "dizziness", "shortness of breath", "nosebleeds",
            
            # Asthma/Respiratory symptoms
            "wheezing", "chest tightness", "breathing difficulty", "night breathing problems",
            
            # Arthritis symptoms
            "joint pain", "joint swelling", "morning stiffness", "limited mobility", 
            "knee pain", "finger stiffness",
            
            # Kidney Disease symptoms
            "lower back pain", "ankle swelling", "reduced urination", "confusion",
            "blood in urine", "loss of appetite",
            
            # Cancer symptoms
            "unexplained weight loss", "unusual lump", "persistent pain", 
            "night sweats", "skin changes", "weight loss", "swelling", "back pain"
        ]
        
        # Load symptoms from CSV if provided
        if symptoms_csv_path and os.path.exists(symptoms_csv_path):
            self.load_symptoms_from_csv(symptoms_csv_path)
            
        # Initialize TF-IDF matrix
        self.symptom_matrix = self.vectorizer.fit_transform([self._preprocess_text(s) for s in self.symptoms])
        
        # Common phrases for symptoms (for pattern matching)
        self.common_phrases = {
            # Basic symptoms
            "fever": ["feeling hot", "high temperature", "burning up", "running a temperature", "I have night sweats and fever", "night sweats and fever"],
            "headache": ["head hurts", "head pain", "head is pounding", "migraine", "head is throbbing", "severe headaches", "I have severe headaches", "I have nosebleeds and headaches", "nosebleeds and headaches"],
            "cough": ["coughing", "hacking", "clearing throat", "dry cough", "wet cough", "persistent cough", "I am wheezing and have a persistent cough", "persistent cough"],
            "fatigue": ["tired", "exhausted", "no energy", "feeling weak", "lethargic", "drained", "feel very tired", "feeling very tired", "I have blurred vision and feel very tired", "feel constantly tired", "constantly tired"],
            "nausea": ["feeling sick", "want to throw up", "queasy", "stomach upset", "feeling ill", "I feel nauseous", "feel nauseous"],
            "vomiting": ["throwing up", "being sick", "puking", "heaving", "retching"],
            "diarrhea": ["loose stool", "runny stool", "watery stool", "frequent bowel movements"],
            
            # Diabetes symptoms
            "excessive thirst": ["feeling very thirsty", "I am feeling very thirsty", "thirsty all the time", "constantly thirsty", "excessive thirst", "feel constantly hungry and thirsty", "constantly hungry and thirsty"],
            "frequent urination": ["urinating frequently", "frequent urination", "urinate often", "going to bathroom often", "I am feeling very thirsty and urinating frequently"],
            "blurred vision": ["blurred vision", "vision is blurry", "can't see clearly", "blurry eyes", "I have blurred vision"],
            "slow healing": ["wounds healing slowly", "my wounds are healing slowly", "slow wound healing", "wounds are healing slowly"],
            "tingling": ["tingling in hands", "tingling in feet", "hands and feet feel numb", "numbness and tingling", "I have tingling in my hands and feet", "tingling in my hands and feet"],
            "weakness": ["feel weak", "feeling weak", "I feel weak", "my wounds are healing slowly and I feel weak"],
            "excessive hunger": ["constantly hungry", "feel constantly hungry", "excessive hunger", "hungry all the time"],
            
            # Hypertension symptoms
            "chest pain": ["pain in chest", "chest discomfort", "chest tightness", "heart pain", "I have severe headaches and chest pain", "severe headaches and chest pain", "my chest hurts", "chest hurts"],
            "dizziness": ["feel dizzy", "feeling dizzy", "I feel dizzy", "dizzy", "lightheaded", "feel lightheaded", "I feel lightheaded"],
            "shortness of breath": ["can't breathe", "hard to breathe", "difficulty breathing", "breathless", "out of breath", "I feel dizzy and have shortness of breath", "have shortness of breath"],
            "nosebleeds": ["nosebleeds", "nose bleeding", "I have nosebleeds"],
            
            # Asthma/Respiratory symptoms
            "wheezing": ["wheezing", "I am wheezing", "wheeze", "whistling sound when breathing"],
            "chest tightness": ["chest feels tight", "my chest feels tight", "chest tightness", "tight chest"],
            "breathing difficulty": ["difficulty breathing", "I have difficulty breathing", "hard to breathe", "feel short of breath", "short of breath"],
            "night breathing problems": ["wake up at night gasping", "I wake up at night gasping for air", "gasping for air", "night breathing problems"],
            
            # Arthritis symptoms
            "joint pain": ["joints hurt", "joint pain", "painful joints", "my joints are swollen and painful", "joints are swollen and painful"],
            "joint swelling": ["swollen joints", "joints are swollen", "joint swelling"],
            "morning stiffness": ["morning stiffness", "I have morning stiffness", "stiff in the morning", "stiffness in morning"],
            "limited mobility": ["limited mobility", "limited movement", "hard to move", "difficulty moving"],
            "knee pain": ["knees hurt", "knee pain", "my knees hurt when I walk up stairs", "knees hurt when I walk"],
            "finger stiffness": ["fingers are stiff", "my fingers are stiff", "stiff fingers", "finger stiffness", "fingers hard to move"],
            
            # Kidney Disease symptoms
            "lower back pain": ["lower back pain", "I have lower back pain", "back pain", "pain in my back"],
            "ankle swelling": ["swelling in ankles", "ankle swelling", "swelling in my ankles", "ankles are swollen"],
            "reduced urination": ["urinating less", "I am urinating less", "less urination", "decreased urination"],
            "confusion": ["feel confused", "I feel confused", "confused", "mental confusion"],
            "blood in urine": ["blood in urine", "I have blood in my urine", "bloody urine", "urine with blood"],
            "loss of appetite": ["no appetite", "I have no appetite", "loss of appetite", "don't feel like eating"],
            
            # Cancer symptoms
            "unexplained weight loss": ["unexplained weight loss", "I have unexplained weight loss", "losing weight without trying", "sudden weight loss"],
            "unusual lump": ["unusual lump", "I found an unusual lump", "found a lump", "lump in body"],
            "persistent pain": ["persistent pain", "constant pain", "pain that won't go away"],
            "night sweats": ["night sweats", "I have night sweats", "sweating at night", "wake up sweating"],
            "skin changes": ["changes in skin", "I notice changes in my skin", "skin changes", "changes in moles", "mole changes"],
            
            # Disease-specific patterns
            "diabetes": ["high sugar", "blood sugar", "diabetic symptoms", "diabetes condition"],
            "hypertension": ["high blood pressure", "blood pressure high", "hypertensive"],
            "asthma": ["asthmatic", "breathing problems", "respiratory issues"],
            "arthritis": ["joint disease", "joint problems"],
            "kidney disease": ["kidney problems", "kidney failure", "kidney damage", "renal issues", "kidney stones"],
            "cancer": ["tumor", "malignancy", "growth", "mass", "oncology"]
        }
        
        # Direct disease mentions
        self.direct_disease_mentions = {
            "diabetes": ["diabetes", "diabetic", "sugar disease", "high sugar disease"],
            "hypertension": ["hypertension", "high blood pressure", "hbp", "blood pressure disease"],
            "asthma": ["asthma", "asthmatic", "breathing disease"],
            "arthritis": ["arthritis", "joint disease", "rheumatoid", "osteoarthritis"],
            "kidney disease": ["kidney disease", "kidney", "renal disease", "renal failure", "kidney problems", "kidney stones", "suffering from kidney", "kidney issue", "kidney condition", "kidney pain"],
            "cancer": ["cancer", "tumor", "malignancy", "oncology", "carcinoma", "leukemia", "lymphoma"]
        }
        
        # Common misspellings
        self.misspellings = {
            "fever": ["feaver", "feavor", "fiver"],
            "headache": ["headach", "headake", "headeache"],
            "diabetes": ["diabetis", "diabeties", "diabites", "diabetus"],
            "hypertension": ["hypertention", "hypertenshion", "high blood presure"],
            "asthma": ["azma", "asma", "athsma"],
            "arthritis": ["artritis", "arthrites", "arthritus"],
            "kidney": ["kidny", "kidnee", "jidney", "kindey"],
            "cancer": ["canser", "kancer", "cancr"]
        }
        
        logger.info(f"EnhancedSymptomExtractor initialized with {len(self.symptoms)} symptoms")
        
    def load_symptoms_from_csv(self, csv_path):
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                # Skip header if exists
                if csv.Sniffer().has_header(f.read(1024)):
                    f.seek(0)
                    next(reader)
                
                self.symptoms = []
                for row in reader:
                    if row:  # Check if row is not empty
                        self.symptoms.append(row[0].strip().lower())
                        
            logger.info(f"Loaded {len(self.symptoms)} symptoms from {csv_path}")
        except Exception as e:
            logger.error(f"Error loading symptoms from CSV: {e}")
            # Fall back to default symptoms
    
    def _preprocess_text(self, text):
        """Preprocess text: lowercase, remove punctuation, remove stopwords"""
        text = text.lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        tokens = simple_tokenize(text)
        tokens = [token for token in tokens if token not in self.stop_words]
        return ' '.join(tokens)
    
    def _get_similarity_score(self, user_text, symptom):
        """Calculate TF-IDF cosine similarity between user text and symptom"""
        preprocessed_text = self._preprocess_text(user_text)
        text_vector = self.vectorizer.transform([preprocessed_text])
        symptom_idx = self.symptoms.index(symptom)
        similarity = cosine_similarity(text_vector, self.symptom_matrix[symptom_idx])
        return similarity[0][0]
    
    def _check_direct_disease_mention(self, text):
        """Check if text directly mentions a disease"""
        text_lower = text.lower()
        found_diseases = []
        
        # Check for direct disease mentions
        for disease, phrases in self.direct_disease_mentions.items():
            for phrase in phrases:
                # Check for exact match or phrase as part of a word boundary
                if phrase in text_lower or any(word.startswith(phrase) or word.endswith(phrase) for word in text_lower.split()):
                    found_diseases.append(disease)
                    break
        
        # Check for misspellings
        for disease, misspellings in self.misspellings.items():
            if disease in self.direct_disease_mentions:  # Only check diseases
                for misspelling in misspellings:
                    if misspelling in text_lower:
                        found_diseases.append(disease)
                        break
        
        # Special case for kidney - if "kidney" appears anywhere in the text
        if "kidney" in text_lower and "kidney disease" not in found_diseases:
            found_diseases.append("kidney disease")
        
        return list(set(found_diseases))  # Remove duplicates
    
    def extract_symptoms(self, text):
        """Extract symptoms from text using multiple methods"""
        extracted_symptoms = set()
        
        # Check for direct disease mentions first
        direct_diseases = self._check_direct_disease_mention(text)
        if direct_diseases:
            # Return the diseases as "symptoms" for further processing
            logger.info(f"Direct disease mentions found: {direct_diseases}")
            return direct_diseases
        
        # Method 1: Pattern matching for common phrases
        for symptom, phrases in self.common_phrases.items():
            for phrase in phrases:
                if phrase in text.lower():
                    extracted_symptoms.add(symptom)
                    break
        
        # Method 2: Check for misspellings
        for symptom, misspellings in self.misspellings.items():
            if symptom not in self.direct_disease_mentions:  # Only check symptoms
                for misspelling in misspellings:
                    if misspelling in text.lower():
                        extracted_symptoms.add(symptom)
                        break
        
        # Method 3: Direct symptom mention
        text_tokens = set(simple_tokenize(text.lower()))
        for symptom in self.symptoms:
            # For multi-word symptoms, check if all words are in the text
            symptom_words = set(simple_tokenize(symptom.lower()))
            if symptom_words.issubset(text_tokens):
                extracted_symptoms.add(symptom)
        
        # Method 4: TF-IDF similarity for more complex matches
        if not extracted_symptoms and len(self.symptoms) > 0:  # Only if no symptoms found by simpler methods
            try:
                preprocessed_text = self._preprocess_text(text)
                text_vector = self.vectorizer.transform([preprocessed_text])
                similarities = cosine_similarity(text_vector, self.symptom_matrix)[0]
                
                # Get top 3 symptoms with similarity > 0.2
                top_indices = np.argsort(similarities)[::-1][:3]
                for idx in top_indices:
                    if similarities[idx] > 0.2:  # Threshold for similarity
                        extracted_symptoms.add(self.symptoms[idx])
            except Exception as e:
                logger.error(f"Error in TF-IDF similarity matching: {e}")
                # Continue with symptoms found by other methods
        
        logger.info(f"Extracted symptoms: {extracted_symptoms}")
        return list(extracted_symptoms)
