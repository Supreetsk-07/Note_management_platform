from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class User(AbstractUser):
    ROLE_CHOICES = (
        ('FACULTY','Faculty'),
    )
    role = models.CharField(max_length=10,choices=ROLE_CHOICES)
    is_approved = models.BooleanField(default=False)
    
class Department(models.Model):
    DEPARTMENT_CHOICES = (
        ('COMPUTER SCIENCE & COULD COMPUTING AND BIG DATA','CS & CC'),
        ('CIVIL ENGINEERING','CIVIL'),
        ('ELECTRICAL AND COMMUNICATION ENGINEERING','E&C'),
        ('MECHANICAL ENGINEERING','ME')
    )
    dep_name = models.CharField(max_length=100, choices=DEPARTMENT_CHOICES)
    
    def __str__(self):
        return self.dep_name
       
class Course(models.Model):
    dep_name = models.ForeignKey(Department, on_delete=models.CASCADE , related_name='courses')
    c_name = models.CharField(max_length=50,unique=True)
    
    def __str__(self):
        return self.c_name
    
class FacultyProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='Department')
    course = models.ManyToManyField(Course)
    profile_img = models.ImageField(upload_to='faculty/', blank=True, null=True)

    def __str__(self):
        return self.user.username

class Announcement(models.Model):
    message = models.CharField(max_length=255, verbose_name="Announcement Message")
    
    link = models.CharField(max_length=200, default='/schedule/', verbose_name="Target Link")
    
    is_active = models.BooleanField(default=True, verbose_name="Show on Website?")
    image = models.ImageField(upload_to='announcements/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message

