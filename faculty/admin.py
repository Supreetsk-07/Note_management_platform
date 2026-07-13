from django.contrib import admin
from .models import User,Course,Department,Announcement

from Notes.models import AllowedRegisterID, StudentProfile

admin.site.register(User)
# This makes the tables visible at 127.0.0.1:8000/admin/
admin.site.register(AllowedRegisterID)
admin.site.register(StudentProfile)
admin.site.register(Department)
admin.site.register(Course)
admin.site.register(Announcement)