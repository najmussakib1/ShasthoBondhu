from django.db import models

# Create your models here.
from django.contrib.auth.models import User

class Profile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    dob = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=5, null=True, blank=True)
    blood_group = models.CharField(max_length=3, null=True, blank=True)
    sleep_hours = models.FloatField(null=True, blank=True)
    weight = models.FloatField(null=True, blank=True)
    height = models.FloatField(null=True, blank=True)
    exercise_minutes = models.FloatField(null=True, blank=True)
    smoke = models.CharField(max_length=20, choices=[('no','No'),('yes','Yes'),('occasionally','Occasionally')], default='no')
    foods = models.TextField(blank=True)
    bmi = models.FloatField(null=True,blank=True)
    bmr = models.FloatField(null=True,blank=True)
    consumed = models.FloatField(null=True,blank=True,default=0)
    disease_history = models.TextField(blank=True,default="[]")
    bp = models.TextField(blank=True,null=True)
    medication_break= models.TextField(blank=True,null=True)
    medication_lunch= models.TextField(blank=True,null=True)
    medication_dinner= models.TextField(blank=True,null=True)
    def __str__(self):
        return self.user.username

class appointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,blank=True,null=True)
    phone = models.TextField(blank=True,null=True)
    doctor = models.TextField(blank=True,null=True)
    def __str__(self):
        return self.doctor

class ambulance_appointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,blank=True,null=True)
    phone = models.TextField(blank=True,null=True)
    patient = models.TextField(blank=True,null=True)
    def __str__(self):
        return self.patient


class DailyActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    activities = models.JSONField(default=list)  # List of activity objects

    def __str__(self):
        return f"{self.user.username} - {self.date}"

class MedicineOrder(models.Model):
    phone = models.TextField(blank=True,null=True)
    name = models.TextField(blank=True,null=True)
    Address = models.TextField(blank=True,null=True)
    MedicineName = models.TextField(blank=True,null=True)

class Pathology_book(models.Model):
    phone = models.TextField(blank=True,null=True)
    name = models.TextField(blank=True,null=True)
    center = models.TextField(blank=True,null=True)
    testname = models.TextField(blank=True,null=True)
    date = models.DateField(null=True,blank=True)