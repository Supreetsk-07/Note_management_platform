
from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden,FileResponse
from faculty.models import FacultyProfile ,Course, Department, Announcement
from .models import Note,StudentProfile, CIEMark
from django.db.models import Q
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
import os

def index(request):
    return render(request,"index.html")

@login_required(login_url='login')
def faculty_dashboard(request):
    user = request.user

    # role + approval check
    if user.role != 'FACULTY':
        return HttpResponseForbidden("Only faculty allowed")

    if not user.is_approved:
        return HttpResponseForbidden("Approval pending")

    profile = FacultyProfile.objects.filter(user=user).first()
    notes = Note.objects.filter(faculty=request.user)
    context = {
        "profile": profile,
        "notes" : notes,
    }
    return render(request, "faculty_dashboard2.html", context)

@login_required(login_url='login')
def add_note(request, course_id=None):
    user = request.user

    if user.role != 'FACULTY':
        return HttpResponseForbidden("Only faculty can add notes")

    if not user.is_approved:
        return HttpResponseForbidden("Approval pending")

    profile = get_object_or_404(FacultyProfile, user=user)

    # ✅ faculty ge assigned courses matra
    courses = profile.course.all()

    selected_course = None
    if course_id:
        selected_course = get_object_or_404(
            Course,
            id=course_id,
            facultyprofile=profile   # 🔐 security
        )

    if request.method == "POST":
        title = request.POST.get("title")
        course_id = request.POST.get("course")
        file = request.FILES.get("file")

        course = get_object_or_404(
            Course,
            id=course_id,
            facultyprofile=profile
        )

        Note.objects.create(
            faculty=user,
            department=profile.department,
            course=course,          # ✅ Course object
            title=title,
            file=file
        )

        return redirect("faculty_dashboard")

    return render(request, "add_note.html", {
        "courses": courses,
        "selected_course": selected_course,
        "department": profile.department
    })

@login_required
def edit_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, faculty=request.user)

    if request.method == "POST":
        note.title = request.POST.get("title")

        if request.FILES.get("file"):
            note.file = request.FILES.get("file")

        note.save()
        return redirect("faculty_dashboard")

    return render(request, "edit_note.html", {"note": note})

@login_required
def delete_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, faculty=request.user)

    if request.method == "POST":
        note.file.delete()
        note.delete()
        return redirect("faculty_dashboard")
    
    return render(request, "delete_note.html", {"note": note})

@login_required
def view_note(request, id):
    note = get_object_or_404(Note, id=id, faculty=request.user)
    return FileResponse(open(note.file.path, 'rb'))

@login_required
def download_note(request, id):
    note = get_object_or_404(Note, id=id, faculty=request.user)
    response = FileResponse(open(note.file.path, 'rb'))
    response['Content-Disposition'] = f'attachment; filename="{os.path.basename(note.file.name)}"'
    return response


def note_preview_json(request, note_id):
    # ID ಮೂಲಕ Note ಅನ್ನು ಹುಡುಕುವುದು
    note = get_object_or_404(Note, id=note_id)
    
    # JSON ರೂಪದಲ್ಲಿ Title ಮತ್ತು File URL ಕಳಿಸುವುದು
    return JsonResponse({
        'title': note.title,
        'file': note.file.url  # ಇದು file path ಅನ್ನು ಕೊಡುತ್ತದೆ (media/notes/abc.pdf)
    })

# 2. GET NOTES FOR COURSE (Notes ಲೋಡ್ ಮಾಡಲು)
def get_notes_json(request, course_id):
    notes = Note.objects.filter(course_id=course_id)
    data = []
    for n in notes:
        data.append({
            'id': n.id,
            'title': n.title,
            'faculty': n.faculty.username, # ನಿಮ್ಮ User model ನಲ್ಲಿ username ಇದ್ದರೆ
            'course': n.course.c_name,     # Course model ನಲ್ಲಿ c_name ಇದೆ ಎಂದು ಭಾವಿಸಲಾಗಿದೆ
            'date': n.created_at.strftime("%d %b %Y"),
            'file': n.file.url
        })
    return JsonResponse(data, safe=False)

# 3. GET COURSES (Courses ಲೋಡ್ ಮಾಡಲು)
def get_courses_json(request, dept_id):
    courses = Course.objects.filter(dep_name_id=dept_id)
    data = []
    for c in courses:
        data.append({
            'id': c.id,
            'name': c.c_name
        })
    return JsonResponse(data, safe=False)

# 🔁 AJAX – load courses dynamically
def load_courses(request):
    department_id = request.GET.get("department")
    courses = Course.objects.filter(dep_id=department_id)
    data = [{"id": c.id, "name": c.c_name} for c in courses]
    return JsonResponse(data, safe=False)


from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password

from .models import AllowedRegisterID, StudentProfile # Make sure to import it

def student_register(request):
    departments = Department.objects.all()

    if request.method == "POST":
        register_id = request.POST.get("register_id")
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        department_id = request.POST.get("department")
        profile_img = request.FILES.get("profile_img")

        # ---------------------------------------------------------
        # 1. SECURITY CHECK: Is this Register ID defined by Admin?
        # ---------------------------------------------------------
        try:
            allowed_id = AllowedRegisterID.objects.get(register_id=register_id)
        except AllowedRegisterID.DoesNotExist:
            messages.error(request, "Access Denied: Your Register ID is not in the college database.")
            return redirect("student_register")

        # ---------------------------------------------------------
        # 2. SECURITY CHECK: Has this ID already been used?
        # ---------------------------------------------------------
        if allowed_id.is_claimed:
            messages.error(request, "An account has already been registered with this ID.")
            return redirect("student_register")

        # 3. All checks passed! Create the student profile
        StudentProfile.objects.create(
            register_id=register_id,
            name=name,
            email=email,
            password=make_password(password),
            department_id=department_id,
            profile_img=profile_img,
        )

        # 4. Mark the Admin's ID as 'claimed' so it can't be reused
        allowed_id.is_claimed = True
        allowed_id.save()

        messages.success(request, "Registration successful. Please login.")
        return redirect("student_login")

    return render(request, "student_register.html", {"departments": departments})


def student_login(request):
    if request.method == "POST":
        # Get register_id from the HTML form instead of email
        register_id = request.POST.get("register_id") 
        password = request.POST.get("password")

        try:
            # Search database using register_id
            student = StudentProfile.objects.get(register_id=register_id)
        except StudentProfile.DoesNotExist:
            messages.error(request, "Invalid Register ID or Password")
            return redirect("student_login")

        if not check_password(password, student.password):
            messages.error(request, "Invalid Register ID or Password")
            return redirect("student_login")

        request.session["student_id"] = student.id
        return redirect("student_dashboard")

    return render(request, "student_login.html")

@login_required
def student_dashboard(request):
    student_id = request.session.get("student_id")

    if not student_id:
        return redirect("student_login")

    student = get_object_or_404(StudentProfile, id=student_id)
    
    notes = Note.objects.filter(
        department=student.department
    ).select_related("course", "faculty").order_by("-created_at")
    
    departments = Department.objects.all()
    announcement = Announcement.objects.filter(is_active=True).last() 
    my_marks = CIEMark.objects.filter(student=student).order_by('course__c_name')
       
    return render(request, "student_dashboard1.html", {
        "student": student,
        "departments": departments,
        "notes":notes,
        "announcement": announcement,
        "my_marks": my_marks,
    })

@login_required(login_url='login')
def CIE_marks(request):
    user = request.user
    if user.role != 'FACULTY':
        return HttpResponseForbidden("Only faculty can add marks")
        
    profile = get_object_or_404(FacultyProfile, user=user)
    courses = profile.course.all() 

    if request.method == "POST":
        register_id = request.POST.get("register_id")
        course_id = request.POST.get("course")
        exam_type = request.POST.get("exam_type")
        marks_obtained = float(request.POST.get("marks_obtained")) # Float ಗೆ ಕನ್ವರ್ಟ್ ಮಾಡಿ
        max_marks = float(request.POST.get("max_marks", 50))
        
        # 🆕 ಫೈಲ್ ಪಡೆಯುವುದು
        assignment_file = request.FILES.get("assignment_file") 

        try:
            student = StudentProfile.objects.get(register_id=register_id)
            course = get_object_or_404(Course, id=course_id, facultyprofile=profile)

            # ಡೇಟಾ ಸೇವ್ ಮಾಡುವುದು
            mark, created = CIEMark.objects.update_or_create(
                student=student,
                course=course,
                exam_type=exam_type,
                defaults={
                    'marks_obtained': marks_obtained,
                    'max_marks': max_marks
                }
            )
            
            # 🆕 ಫೈಲ್ ಅಪ್‌ಲೋಡ್ ಆಗಿದ್ದರೆ ಸೇವ್ ಮಾಡುವುದು
            if assignment_file:
                mark.assignment_file = assignment_file
                mark.save()

            messages.success(request, f"Marks & Assignment updated for {register_id}")
            return redirect('CIE-marks')
            
        except StudentProfile.DoesNotExist:
            messages.error(request, f"Student ID {register_id} not found.")
            return redirect('CIE-marks')

    return render(request, "add-CIE-marks.html", {"courses": courses})

def student_logout(request):
    request.session.flush()
    return redirect("student_login")

def view_CIE_Marks(request):
    student_id = request.session.get("student_id")
    
    # ಲಾಗಿನ್ ಆಗಿಲ್ಲದಿದ್ದರೆ ಲಾಗಿನ್ ಪೇಜ್‌ಗೆ ಹೋಗಲಿ
    if not student_id:
        return redirect("student_dashboard")

    student = get_object_or_404(StudentProfile, id=student_id)
    
    # ವಿದ್ಯಾರ್ಥಿಯ ಎಲ್ಲಾ ಅಂಕಗಳನ್ನು ಪಡೆಯುವುದು
    my_marks = CIEMark.objects.filter(student=student).order_by('course__c_name')

    return render(request, "student-CIE-marks.html", {
        "student": student,
        "my_marks": my_marks
    })