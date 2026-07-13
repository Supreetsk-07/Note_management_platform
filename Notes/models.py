from django.db import models
from faculty.models import Department ,Course
from django.conf import settings


class Note(models.Model):
    faculty = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='notes/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

# Create your models here.
# This is the table the Admin will use to add valid student IDs
class AllowedRegisterID(models.Model):
    register_id = models.CharField(max_length=50, unique=True)
    is_claimed = models.BooleanField(default=False) # Turns True once the student registers

    def __str__(self):
        return f"{self.register_id} (Claimed: {self.is_claimed})"

# Keep your StudentProfile from the previous step, but ensure it has the register_id field:
# class StudentProfile(models.Model):
#     register_id = models.CharField(max_length=50, unique=True, null=True) 
#     ... (rest of your fields)


class StudentProfile(models.Model):
    register_id = models.CharField(max_length=50, unique=True, null=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)

    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    profile_img = models.ImageField(upload_to='Student/', blank=True, null=True)
    
    def __str__(self):
        return self.name

class CIEMark(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="cie_marks")
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    exam_type = models.CharField(max_length=100) 
    marks_obtained = models.FloatField()
    max_marks = models.FloatField(default=50.0)
    
    # 🆕 ಹೊಸ ಫೀಲ್ಡ್: Assignment File (ಕಡಿಮೆ ಅಂಕ ಬಂದವರಿಗೆ ಮಾತ್ರ)
    assignment_file = models.FileField(upload_to='remedial_assignments/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.register_id} - {self.course.c_name}: {self.marks_obtained}" 
    
