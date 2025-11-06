from django.contrib import admin
from .models import *
# Register your models here.
admin.site.register(Profile)
admin.site.register(appointment)
admin.site.register(ambulance_appointment)
admin.site.register(DailyActivity)
admin.site.register(MedicineOrder)
admin.site.register(Pathology_book)