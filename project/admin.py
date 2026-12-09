# File: admin.py
# Author: Jordan Yin (jordany@bu.edu), 12/8/2026
# Description: Register study-spot application models in the Django admin.

from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Profile)
admin.site.register(Tag)
admin.site.register(StudySpot)
admin.site.register(UserRanking)
admin.site.register(UserSavedSpot)