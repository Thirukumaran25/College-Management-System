from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.utils import timezone
from .forms import TeacherRegisterForm, StudentRegisterForm, AttendanceForm, MarksForm
from .models import Teacher, Student, Course, Attendance, Marks, Exam


# =========================
# AUTHENTICATION
# =========================
def login_view(request):
    """Handles user login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('core:dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'core/login.html')


def logout_view(request):
    """Allow logout via GET or POST for simplicity"""
    if request.method in ['POST', 'GET']:
        logout(request)
        messages.info(request, "You have been logged out.")
        return redirect('core:login')
    else:
        messages.error(request, "Invalid logout method.")
        return redirect('core:dashboard')


# =========================
# REGISTRATION VIEWS
# =========================
def register_teacher(request):
    if request.method == 'POST':
        form = TeacherRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            Teacher.objects.create(
                user=user,
                subject_specialization=form.cleaned_data['subject_specialization'],
                phone=form.cleaned_data['phone']
            )
            messages.success(request, "Teacher registered successfully! Please login.")
            return redirect('core:login')
    else:
        form = TeacherRegisterForm()
    return render(request, 'core/register_teacher.html', {'form': form})


def register_student(request):
    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Create or get course
            course_name = form.cleaned_data['course']
            course, _ = Course.objects.get_or_create(
                name=course_name,
                code=course_name[:5].upper()
            )

            Student.objects.create(
                user=user,
                roll_number=form.cleaned_data['roll_number'],
                course=course,
                parent_email=form.cleaned_data['parent_email']
            )

            messages.success(request, "Student registered successfully! Please login.")
            return redirect('core:login')
    else:
        form = StudentRegisterForm()
    return render(request, 'core/register_student.html', {'form': form})


def register_parent(request):
    """Parent accounts are auto-managed"""
    messages.info(request, "Parent accounts are auto-managed. Please use your registered email to view student performance.")
    return redirect('core:login')


# =========================
# DASHBOARD VIEWS
# =========================
@login_required
def dashboard(request):
    """Redirect user to appropriate dashboard"""
    if hasattr(request.user, 'teacher'):
        return redirect('core:teacher_dashboard')
    elif hasattr(request.user, 'student'):
        return redirect('core:student_detail', student_id=request.user.student.id)
    else:
        return redirect('core:parent_portal')


@login_required
def teacher_dashboard(request):
    """Dashboard for teachers"""
    if not hasattr(request.user, 'teacher'):
        messages.error(request, "Access denied.")
        return redirect('core:dashboard')

    students = Student.objects.all()
    courses = Course.objects.all()
    exams = Exam.objects.all()

    context = {
        'students': students,
        'courses': courses,
        'exams': exams,
    }
    return render(request, 'core/teacher_dashboard.html', context)


@login_required
def student_detail(request, student_id):
    """View student details and performance"""
    student = get_object_or_404(Student, id=student_id)
    marks = Marks.objects.filter(student=student)

    for mark in marks:
        if mark.total_marks and mark.total_marks > 0:
            mark.percentage = (mark.marks_obtained / mark.total_marks) * 100
        else:
            mark.percentage = 0
            
    attendance = Attendance.objects.filter(student=student)

    # Restrict access
    if request.user != student.user and not hasattr(request.user, 'teacher'):
        messages.error(request, "Access denied.")
        return redirect('core:dashboard')

    context = {
        'student': student,
        'marks': marks,
        'attendance': attendance,
    }
    return render(request, 'core/student_detail.html', context)


@login_required
def parent_portal(request):
    """Parent view of student performance"""
    students = Student.objects.filter(parent_email=request.user.email)
    if not students.exists():
        messages.warning(request, "No student records found for this email.")
    context = {'students': students}
    return render(request, 'core/parent_portal.html', context)


# =========================
# ATTENDANCE & MARKS
# =========================
@login_required
def record_attendance(request):
    """Teacher marks student attendance"""
    if not hasattr(request.user, 'teacher'):
        messages.error(request, "Access denied.")
        return redirect('core:dashboard')

    students = Student.objects.all()

    if request.method == 'POST':
        for student in students:
            status = request.POST.get(f'status_{student.id}', 'absent')
            Attendance.objects.update_or_create(
                student=student,
                date=request.POST.get('date'),
                defaults={'status': status}
            )
        messages.success(request, "Attendance recorded successfully.")
        return redirect('core:teacher_dashboard')

    form = AttendanceForm()
    context = {'form': form, 'students': students}
    return render(request, 'core/record_attendance.html', context)


# =========================
# ATTENDANCE & MARKS (record_marks function)
# =========================
@login_required
def record_marks(request):
    if not hasattr(request.user, 'teacher'):
        messages.error(request, "Access denied.")
        return redirect('core:dashboard')

    students = Student.objects.all()
    subjects = ['Math', 'Science', 'English', 'History', 'Computer']

    if request.method == 'POST':
        exam_name = request.POST.get('exam_name', 'Current Assessment') 
        exam_date_str = request.POST.get('exam_date')
        if exam_date_str:
             from datetime import datetime
             exam_date = datetime.strptime(exam_date_str, '%Y-%m-%d').date()
        else:
             exam_date = timezone.now().date()
             
        current_exam, _ = Exam.objects.get_or_create(
             name=exam_name, 
             date=exam_date,
             defaults={'name': exam_name, 'date': exam_date}
        )

        for student in students:
            for subject in subjects:
                marks_value = request.POST.get(f'marks_{student.id}_{subject}')
                total_value = request.POST.get(f'total_{student.id}_{subject}', 100)
                
                try:
                    marks_obtained = int(marks_value) if marks_value else None
                    total_marks = int(total_value)
                except ValueError:
                    continue 
                    
                if marks_obtained is not None:
                    Marks.objects.update_or_create(
                        student=student,
                        exam=current_exam, 
                        subject=subject,   
                        defaults={
                            'marks_obtained': marks_obtained,
                            'total_marks': total_marks
                        }
                    )
        messages.success(request, "Marks recorded successfully.")
        return redirect('core:teacher_dashboard')

    exams = Exam.objects.all()
    
    form = MarksForm() 
    context = {'form': form, 'students': students, 'subjects': subjects, 'exams': exams}
    return render(request, 'core/record_marks.html', context)

