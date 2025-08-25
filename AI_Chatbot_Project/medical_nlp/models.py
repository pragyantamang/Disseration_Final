from django.db import models

class Symptom(models.Model):
    name = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return self.name

class Disease(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    symptoms = models.ManyToManyField(Symptom, through='DiseaseSymptom')
    specialist_type = models.CharField(max_length=50, blank=True, null=True)
    
    def __str__(self):
        return self.name

class DiseaseSymptom(models.Model):
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE)
    symptom = models.ForeignKey(Symptom, on_delete=models.CASCADE)
    weight = models.FloatField(default=1.0)  # How strongly this symptom indicates the disease
    
    class Meta:
        unique_together = ['disease', 'symptom']
    
    def __str__(self):
        return f"{self.symptom.name} → {self.disease.name}"
