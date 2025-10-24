from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# =========================
# Course Model
# =========================
class Course(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


# =========================
# Teacher Model
# =========================
class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher')
    subject_specialization = models.CharField(max_length=200)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.subject_specialization}"

    class Meta:
        ordering = ['user__first_name']


# =========================
# Student Model
# =========================
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student')
    roll_number = models.CharField(max_length=50, unique=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, related_name='students')
    parent_email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.roll_number})"

    class Meta:
        ordering = ['roll_number']

    # ----- Helper Methods -----
    def average_marks(self):
        marks = self.marks.all()
        if marks.exists():
            total_obtained = sum(m.marks_obtained for m in marks)
            total_full = sum(m.total_marks for m in marks)
            return (total_obtained / total_full) * 100 if total_full > 0 else 0
        return 0

    def attendance_percentage(self):
        total = self.attendance_records.count()
        if total == 0:
            return 0
        present = self.attendance_records.filter(status='present').count()
        return (present / total) * 100


# =========================
# Exam Model
# =========================
class Exam(models.Model):
    name = models.CharField(max_length=100)
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.date.strftime('%b %Y')})"

    class Meta:
        ordering = ['-date']


# =========================
# Attendance Model
# =========================
class Attendance(models.Model):
    STATUS_CHOICES = (
        ('present', 'Present'),
        ('absent', 'Absent'),
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='absent')

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.date} ({self.status})"

    class Meta:
        unique_together = ('student', 'date')
        ordering = ['-date']


# =========================
# Marks Model
# =========================
class Marks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='marks')
    # ADDED 'subject' FIELD
    subject = models.CharField(max_length=100, default='General') 
    marks_obtained = models.PositiveIntegerField(default=0)
    total_marks = models.PositiveIntegerField(default=100)

    def __str__(self):
        # UPDATED __str__ to include subject
        return f"{self.student.user.get_full_name()} - {self.exam.name} ({self.subject}): {self.marks_obtained}/{self.total_marks}"

    class Meta:
        # UPDATED unique_together to include 'subject'
        unique_together = ('student', 'exam', 'subject')
        ordering = ['exam', 'subject'] # Added 'subject' to ordering
