from django import forms
from django.contrib.auth.models import User
from .models import Teacher, Student, Attendance, Marks

# =========================
# Teacher Registration Form
# =========================
class TeacherRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Enter Password'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Confirm Password'
    }))
    subject_specialization = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Subject Specialization'
    }))
    phone = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Phone Number'
    }))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get("password")
        confirm_pwd = cleaned_data.get("confirm_password")
        if pwd and confirm_pwd and pwd != confirm_pwd:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data


# =========================
# Student Registration Form
# =========================
class StudentRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Enter Password'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Confirm Password'
    }))
    roll_number = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Roll Number'
    }))
    course = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Course Name'
    }))
    parent_email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Parent Email'
    }))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get("password")
        confirm_pwd = cleaned_data.get("confirm_password")
        if pwd and confirm_pwd and pwd != confirm_pwd:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data


# =========================
# Attendance Form
# =========================
class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'w-full px-3 py-2 border rounded'}),
            'status': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded'}),
        }


# =========================
# Marks Form (Modified)
# =========================
SUBJECT_CHOICES = [
    ('Math', 'Math'),
    ('Science', 'Science'),
    ('English', 'English'),
    ('History', 'History'),
    ('Computer', 'Computer'),
]

class MarksForm(forms.ModelForm):
    subject = forms.ChoiceField(choices=SUBJECT_CHOICES, widget=forms.Select(attrs={
        'class': 'w-full px-3 py-2 border rounded'
    }))
    marks_obtained = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Enter Marks Obtained'
    }))
    total_marks = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'w-full px-3 py-2 border rounded',
        'placeholder': 'Total Marks',
        'value': 100
    }))

    class Meta:
        model = Marks
        fields = ['student', 'exam', 'subject', 'marks_obtained', 'total_marks']
        widgets = {
            'student': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded'}),
            'exam': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded'}),
        }


