import unittest
from medical_nlp.ml_models.disease_recommendation import DiseaseRecommendation

class TestDiseaseRecommendation(unittest.TestCase):
    def setUp(self):
        self.recommender = DiseaseRecommendation()
    
    def test_direct_disease_recommendation(self):
        # Test direct disease mention
        symptoms = ["diabetes"]
        recommendations = self.recommender.get_recommendations(symptoms)
        
        # Should have diabetes as the top disease
        self.assertTrue(len(recommendations['diseases']) > 0)
        self.assertEqual(recommendations['diseases'][0]['name'].lower(), "diabetes")
        
        # Should have endocrinologist as doctor
        self.assertTrue(len(recommendations['doctors']) > 0)
        self.assertEqual(recommendations['doctors'][0]['specialization'], "Endocrinologist")
    
    def test_symptom_based_recommendation(self):
        # Test symptoms that indicate diabetes
        symptoms = ["excessive thirst", "frequent urination", "weight loss"]
        recommendations = self.recommender.get_recommendations(symptoms)
        
        # Should have diabetes as a disease
        self.assertTrue(len(recommendations['diseases']) > 0)
        has_diabetes = any(d['name'].lower() == "diabetes" for d in recommendations['diseases'])
        self.assertTrue(has_diabetes)
        
        # Should have endocrinologist as doctor
        self.assertTrue(len(recommendations['doctors']) > 0)
        has_endocrinologist = any(d['specialization'] == "Endocrinologist" for d in recommendations['doctors'])
        self.assertTrue(has_endocrinologist)
    
    def test_kidney_disease_recommendation(self):
        # Test kidney disease mention
        symptoms = ["kidney disease"]
        recommendations = self.recommender.get_recommendations(symptoms)
        
        # Should have kidney disease as the top disease
        self.assertTrue(len(recommendations['diseases']) > 0)
        self.assertEqual(recommendations['diseases'][0]['name'].lower(), "kidney disease")
        
        # Should have nephrologist as doctor
        self.assertTrue(len(recommendations['doctors']) > 0)
        self.assertEqual(recommendations['doctors'][0]['specialization'], "Nephrologist")
    
    def test_multiple_symptoms(self):
        # Test multiple symptoms
        symptoms = ["headache", "chest pain", "shortness of breath"]
        recommendations = self.recommender.get_recommendations(symptoms)
        
        # Should have hypertension as a disease
        self.assertTrue(len(recommendations['diseases']) > 0)
        has_hypertension = any(d['name'].lower() == "hypertension" for d in recommendations['diseases'])
        self.assertTrue(has_hypertension)
    
    def test_no_symptoms(self):
        # Test with no symptoms
        symptoms = []
        recommendations = self.recommender.get_recommendations(symptoms)
        
        # Should have empty results
        self.assertEqual(len(recommendations['diseases']), 0)
        self.assertEqual(len(recommendations['doctors']), 0)
        self.assertEqual(len(recommendations['hospitals']), 0)

if __name__ == '__main__':
    unittest.main()
