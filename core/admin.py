from django.contrib import admin
from .models import *

admin.site.register(UserProfile)
admin.site.register(Lesson)
admin.site.register(PracticeTask)
admin.site.register(UserProgress)
admin.site.register(PracticeSubmission)