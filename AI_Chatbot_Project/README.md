# AI Healthcare Chatbot Project

A Django-based healthcare chatbot that helps users identify potential medical conditions based on symptoms described in simple language, and recommends appropriate doctors and hospitals.

## Features

- **Natural Language Symptom Analysis**: Understand symptoms described in everyday language
- **Disease Prediction**: Identify potential medical conditions based on reported symptoms
- **Doctor Recommendations**: Suggest appropriate specialists based on predicted conditions
- **Hospital Recommendations**: Recommend healthcare facilities that specialize in treating the identified conditions
- **User-Friendly Interface**: Simple chat interface for easy interaction

## Project Structure

- **Core App**: Handles user authentication, profiles, and basic site functionality
- **Medical NLP**: Natural language processing for symptom extraction and disease prediction
  - **Enhanced Symptom Extractor**: Extracts symptoms from user text using NLP techniques
  - **Disease Recommendation System**: Recommends diseases, doctors, and hospitals based on symptoms
  - **Comprehensive Databases**: Symptoms, diseases, doctors, and hospitals with detailed mappings

## Installation

1. Clone the repository:
```
git clone <repository-url>
cd AI_Chatbot_Project
```

2. Create and activate a virtual environment:
```
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```
pip install -r requirements.txt
```

4. Apply migrations:
```
python manage.py migrate
```

5. Load initial data:
```
python manage.py loaddata initial_data
```

6. Run the development server:
```
python manage.py runserver
```

## Usage

1. Navigate to the chat interface at `/medical-nlp/chat/`
2. Describe your symptoms in simple language (e.g., "I've been having headaches and feeling dizzy lately")
3. The system will analyze your symptoms and provide:
   - Identified symptoms
   - Potential medical conditions
   - Recommended specialists
   - Recommended healthcare facilities

## Data Sources

The system uses several databases to provide recommendations:

- **Symptoms Database**: Comprehensive list of medical symptoms with common phrases and descriptions
- **Disease Database**: Medical conditions with categories, descriptions, and specialist types
- **Disease-Symptom Mapping**: Relationships between symptoms and diseases with weighted connections
- **Doctor Database**: Healthcare providers with specializations, hospitals, and ratings
- **Hospital Database**: Healthcare facilities with types, locations, and specialties

## Testing

Run the test suite to verify functionality:

```
python manage.py test
```

## Important Note

This system is for informational purposes only and not a substitute for professional medical advice. Always consult a qualified healthcare provider for medical concerns.
