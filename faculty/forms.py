from django import forms
from .models import Course, Department ,User

class courseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['dep_name', 'c_name']
        
class RegisterFacultyForm(forms.Form):
    username = forms.CharField(max_length=20)
    email = forms.EmailField()
    password = forms.CharField(max_length=10)

class LoginFacultyForm(forms.ModelForm):
      class Meta:
            model = User
            fields = ['username','password']
    
