from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'core'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
     path('register/teacher/', views.register_teacher, name='register_teacher'),
    path('register/student/', views.register_student, name='register_student'),
    path('register/parent/', views.register_parent, name='register_parent'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student/<int:student_id>/', views.student_detail, name='student_detail'),
    path('parent/', views.parent_portal, name='parent_portal'),
    path('teacher/attendance/', views.record_attendance, name='record_attendance'),
    path('teacher/marks/', views.record_marks, name='record_marks'),
]
