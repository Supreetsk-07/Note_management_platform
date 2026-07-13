from django.shortcuts import render,redirect, get_object_or_404
from django.http import HttpResponse,HttpResponseForbidden
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate,login as auth_login,logout
from faculty.models import Course , Department,User,FacultyProfile, Announcement
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import RegisterFacultyForm,LoginFacultyForm
from django.contrib.auth import get_user_model
User = get_user_model()
User.objects.all()

def RegisterFaculty(request):
    if (request.method == 'POST'):
        form = RegisterFacultyForm(request.POST)
        if (form.is_valid()):
            username = request.POST.get("username")
            email = request.POST.get("email")
            password = request.POST.get("password")
            send_mail(
                "register a new faculty",
                f'please Approval as faculty I am {username}',
                email,
                [settings.EMAIL_HOST_USER],
                fail_silently=False
            )    
            user = User.objects.create_user(username = username, email = email, password = password)
            user.is_approval = False
            user.save()
            
            return redirect('faculty_login')
        else:
            messages.error(request, "User is already existed")
    else:    
        form = RegisterFacultyForm()  
    return render(request, 'registefaculty.html',{'form':form})



def Faculty_login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        profile_exists = FacultyProfile.objects.filter(user=user).exists()
        if user is not None:
            auth_login(request, user)
            if profile_exists:
                return redirect("faculty_dashboard")
            else:
                return redirect("create_faculty_profile")   
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "faculty_login.html")

def logout_view(request):
    logout(request)
    return redirect("faculty_login") 

@login_required(login_url='faculty_login')
def create_faculty_profile(request):
    user = request.user

    if user.role != 'FACULTY':
        return HttpResponseForbidden("You are not faculty")

    if not user.is_approved:
        return HttpResponseForbidden("Not approved")
    
    if FacultyProfile.objects.filter(user=user).exists():
        return redirect("faculty_dashboard")

    departments = Department.objects.all()
    courses = Course.objects.none()

    if request.method == "POST":
        department_id = request.POST.get("department")
        course_ids = request.POST.getlist("courses")
        profile_img = request.FILES.get("profile_img")  

        department = Department.objects.get(id=department_id)

        profile, create = FacultyProfile.objects.get_or_create(
            user=user,
            defaults={
                "department": department,
                "profile_img": profile_img
            }
        )

        if not create:
            profile.department = department
            if profile_img:
                profile.profile_img = profile_img
            profile.save()

        profile.course.set(course_ids)
        return redirect("faculty_dashboard")

    if request.GET.get("department"):
        department_id = request.GET.get("department")
        courses = Course.objects.filter(dep_name_id=department_id)

    return render(request, "faculty_profile.html", {
        "departments": departments,
        "courses": courses
    })

@login_required(login_url='login')
def edit_faculty_profile(request):
    user = request.user

    # role + approval check
    if user.role != 'FACULTY':
        return HttpResponseForbidden("Only faculty allowed")

    if not user.is_approved:
        return HttpResponseForbidden("Not approved")

    profile = get_object_or_404(FacultyProfile, user=user)

    departments = Department.objects.all()
    courses = Course.objects.filter(dep_name=profile.department)
    selected_courses = profile.course.all()
    
    if request.method == "POST":
        department_id = request.POST.get("department")
        course_ids = request.POST.getlist("courses")
        profile_img = request.FILES.get("profile_img")

        if department_id:
            profile.department_id = department_id
            courses = Course.objects.filter(dep_name_id=department_id)

        profile.course.set(course_ids)

        if profile_img:
            profile.profile_img = profile_img

        profile.save()
        return redirect("faculty_dashboard")

    context = {
        "profile": profile,
        "departments": departments,
        "courses": courses,
        "selected_courses": selected_courses
    }
    return render(request, "faculty_profile_edit.html", context)

def home(request):
    announcement = Announcement.objects.filter(is_active=True).last()
    
    context = {
        'announcement': announcement
    }
    return render(request, 'student_dashboard1.html', context) # ನಿಮ್ಮ home page template ಹೆಸರು ಹಾಕಿ

# 2. Schedule Page View (ಕ್ಲಿಕ್ ಮಾಡಿದಾಗ ಇಲ್ಲಿಗೆ ಬರುತ್ತಾರೆ)
def schedule_view(request):
    return render(request, 'schedule.html')

def all_announcements(request):
    # ಎಲ್ಲಾ ಅನೌನ್ಸ್‌ಮೆಂಟ್‌ಗಳನ್ನು ದಿನಾಂಕದ ಆಧಾರದ ಮೇಲೆ (ಹೊಸದು ಮೊದಲು) ತರುವುದು
    announcements = Announcement.objects.all().order_by('-created_at')
    
    return render(request, 'all_announcements.html', {
        'announcements': announcements
    })
    


