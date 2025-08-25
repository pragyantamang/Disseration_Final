import unittest
from medical_nlp.ml_models.enhanced_symptom_extractor import EnhancedSymptomExtractor

class TestSymptomExtractor(unittest.TestCase):
    def setUp(self):
        self.extractor = EnhancedSymptomExtractor()
    
    def test_direct_symptom_extraction(self):
        text = "I have a headache and fever"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertIn("headache", symptoms)
        self.assertIn("fever", symptoms)
    
    def test_common_phrases(self):
        text = "My head is pounding and I'm feeling hot"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertIn("headache", symptoms)
        self.assertIn("fever", symptoms)
    
    def test_misspellings(self):
        text = "I have a headeache and feavor"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertIn("headache", symptoms)
        self.assertIn("fever", symptoms)
    
    def test_direct_disease_mention(self):
        text = "I think I have diabetes"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertIn("diabetes", symptoms)
    
    def test_disease_misspellings(self):
        text = "I might have diabetis"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertIn("diabetes", symptoms)
    
    def test_kidney_disease_mention(self):
        text = "I am suffering from kidney disease"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertIn("kidney disease", symptoms)
    
    def test_kidney_misspelling(self):
        text = "I have jidney problems"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertTrue("kidney disease" in symptoms or "kidney" in symptoms)
    
    def test_no_symptoms(self):
        text = "I feel fine today"
        symptoms = self.extractor.extract_symptoms(text)
        self.assertEqual(len(symptoms), 0)

if __name__ == '__main__':
    unittest.main()
