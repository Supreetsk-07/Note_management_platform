from django.urls import path ,include
from .views import RegisterFaculty, Faculty_login_view, logout_view , create_faculty_profile , edit_faculty_profile, schedule_view, all_announcements
from Notes.views import index , faculty_dashboard, add_note, load_courses , edit_note , delete_note ,view_note, download_note, student_dashboard, get_courses_json, get_notes_json, note_preview_json , student_login, student_logout, student_register, CIE_marks, view_CIE_Marks


urlpatterns = [
    path('',index,name='index'), 
    path("faculty/profile/create/", create_faculty_profile, name="create_faculty_profile"),
    path("faculty/profile/edit/", edit_faculty_profile, name="edit_faculty_profile"),
    
    
    path("faculty/dashboard/", faculty_dashboard, name="faculty_dashboard"),
    path("ajax/load-courses/", load_courses, name="ajax_load_courses"),

    
    path('register/', RegisterFaculty, name='Register'),
    path('faculty_login/', Faculty_login_view, name='faculty_login'),
   
    path("logout/", logout_view, name="logout"),

    path("student/register/", student_register, name="student_register"),
    path("student/login/", student_login, name="student_login"),
    path("student/logout/", student_logout, name="student_logout"),
   

    path('add-note/', add_note, name='add_note'),
    path("note/view/<int:id>/", view_note, name="view_note"),
    path("note/edit/<int:note_id>/", edit_note, name="edit_note"),
    path("note/delete/<int:note_id>/", delete_note, name="delete_note"),
    path("note/download/<int:id>/", download_note, name="download_note"),

    path("student/dashboard/", student_dashboard, name="student_dashboard"),
    path('student/dept/<int:dept_id>/courses/', get_courses_json, name='json_courses'),
    path('student/course/<int:course_id>/notes/', get_notes_json, name='json_notes'),
    path('schedule/', schedule_view, name='schedule'),
    path('announcements/all/', all_announcements, name='all_announcements'),
    path('student-CIE/', CIE_marks, name='CIE-marks'),
    path('student/my-marks/', view_CIE_Marks, name='view_CIE_Marks'),
    
    # Preview ಗಾಗಿ ಈ ಲೈನ್ ಮುಖ್ಯ
    # 'view' ಬದಲಿಗೆ 'api/preview' ಎಂದು ಬದಲಾಯಿಸಲಾಗಿದೆ
    path('note/api/preview/<int:note_id>/', note_preview_json, name='json_note_preview'),
    path('ajax/load-courses/', load_courses, name='ajax_load_courses'),

   

]