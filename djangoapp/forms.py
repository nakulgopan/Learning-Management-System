import re

from django import forms
from django.conf import settings
from djangoapp.models import (
    FacultyProfileCorrection,
    File,
    HoDapproval,
    application_form,
    attendance_faculty,
    course,
    courseselected,
    employ_login,
    faculty_login,
    student_login,
    studentsubjects,
    tutorapprovalform,
)

FACULTY_ID_PATTERN = re.compile(r'^KDR/(CSE|CE|EEE|ME|EC)/\d{4}$')


def _college_email_domain():
    return getattr(settings, 'COLLEGE_EMAIL_DOMAIN', 'geckdr.ac.in')


def _validate_college_email(value):
    email = (value or '').strip().lower()
    domain = _college_email_domain()
    if not email.endswith(f'@{domain}'):
        raise forms.ValidationError(f'Email must end with @{domain}')
    return email


class StudentForm(forms.ModelForm):
    s_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = student_login
        fields = '__all__'
        widgets = {
            's_fname': forms.TextInput(attrs={'placeholder': 'First name'}),
            's_lname': forms.TextInput(attrs={'placeholder': 'Last name'}),
            's_DOB': forms.TextInput(attrs={'placeholder': 'DD/MM/YYYY'}),
            'semail': forms.EmailInput(attrs={
                'placeholder': f'name@{_college_email_domain()}',
            }),
            'sphone': forms.TextInput(attrs={'placeholder': 'Phone number'}),
            'adm_no': forms.TextInput(attrs={'placeholder': 'Admission number'}),
            'univ_no': forms.TextInput(attrs={'placeholder': 'University register number'}),
            's_branch': forms.Select(),
            'Semester': forms.Select(),
            'username': forms.TextInput(attrs={
                'placeholder': 'Username',
                'autocomplete': 'username',
            }),
        }

    def clean_semail(self):
        return _validate_college_email(self.cleaned_data.get('semail'))

    def clean_s_branch(self):
        value = self.cleaned_data.get('s_branch')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a branch.')
        return value

    def clean_Semester(self):
        value = self.cleaned_data.get('Semester')
        if value in (None, '', 'Select', '0'):
            raise forms.ValidationError('Please select a semester.')
        return value


class FacultyForm(forms.ModelForm):
    f_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = faculty_login
        fields = '__all__'
        widgets = {
            'title': forms.Select(),
            'f_fname': forms.TextInput(attrs={'placeholder': 'First name'}),
            'f_lname': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'f_Dob': forms.TextInput(attrs={'placeholder': 'DD/MM/YYYY'}),
            'f_email': forms.EmailInput(attrs={
                'placeholder': f'name@{_college_email_domain()}',
            }),
            'f_phone': forms.TextInput(attrs={'placeholder': 'Phone number'}),
            'Faculty_id': forms.TextInput(attrs={
                'placeholder': 'KDR/CSE/0042',
                'pattern': r'KDR/(CSE|CE|EEE|ME|EC)/\d{4}',
                'title': 'Format: KDR/<BRANCH>/<4-digit> e.g. KDR/CSE/0042',
            }),
            'join_date': forms.TextInput(attrs={'placeholder': 'Join date'}),
            'employment': forms.Select(),
            'qualification': forms.Select(),
            'experience': forms.TextInput(attrs={'placeholder': 'e.g. 5 years'}),
            'role': forms.Select(),
            'special_responsibility': forms.Select(),
            'f_username': forms.TextInput(attrs={
                'placeholder': 'Username',
                'autocomplete': 'username',
            }),
        }

    def clean_f_email(self):
        return _validate_college_email(self.cleaned_data.get('f_email'))

    def clean_Faculty_id(self):
        faculty_id = (self.cleaned_data.get('Faculty_id') or '').strip().upper()
        if not FACULTY_ID_PATTERN.match(faculty_id):
            raise forms.ValidationError(
                'Faculty ID must be KDR/<BRANCH>/<4-digit>. '
                'Branches: CSE, CE, EEE, ME, EC. Example: KDR/CSE/0042'
            )
        return faculty_id

    def clean_title(self):
        value = self.cleaned_data.get('title')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a title.')
        return value

    def clean_employment(self):
        value = self.cleaned_data.get('employment')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select an employment type.')
        return value

    def clean_qualification(self):
        value = self.cleaned_data.get('qualification')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a qualification.')
        return value

    def clean_role(self):
        value = self.cleaned_data.get('role')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a role.')
        return value

    def clean_f_branch(self):
        value = self.cleaned_data.get('f_branch')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a branch.')
        return value

    def clean(self):
        cleaned = super().clean()
        faculty_id = cleaned.get('Faculty_id')
        branch = cleaned.get('f_branch')
        if faculty_id and branch and branch != 'Select':
            expected_prefix = f'KDR/{branch}/'
            if not faculty_id.startswith(expected_prefix):
                self.add_error(
                    'Faculty_id',
                    f'Faculty ID branch must match selected branch ({branch}). '
                    f'Expected prefix {expected_prefix}'
                )
        return cleaned


class Liveform(forms.ModelForm):
    class Meta:
        model = File
        fields = '__all__'


class courseform(forms.ModelForm):
    class Meta:
        model = course
        fields = '__all__'


class selectedform(forms.ModelForm):
    class Meta:
        model = courseselected
        fields = ['Semester', 'Courses', 'Branch', 'faculty']


class subject_form(forms.ModelForm):
    class Meta:
        model = studentsubjects
        fields = [
            'Course_1', 'Course_2', 'Course_3', 'Course_4', 'Course_5',
            'firstname', 'lastname', 'admission_no', 'university_no', 'Branch', 'Semester',
        ]


class applicationform(forms.ModelForm):
    class Meta:
        model = application_form
        fields = '__all__'


class tutorapproval_form(forms.ModelForm):
    class Meta:
        model = tutorapprovalform
        fields = '__all__'


class Hodformapproval(forms.ModelForm):
    class Meta:
        model = HoDapproval
        fields = '__all__'


class Attendanceform(forms.ModelForm):
    class Meta:
        model = attendance_faculty
        fields = '__all__'


class FacultyProfileCorrectionForm(forms.ModelForm):
    class Meta:
        model = FacultyProfileCorrection
        fields = [
            'proposed_title',
            'proposed_qualification',
            'proposed_experience',
            'proposed_phone',
            'proposed_photo',
            'reason',
        ]
        widgets = {
            'proposed_title': forms.Select(),
            'proposed_qualification': forms.Select(),
            'proposed_experience': forms.TextInput(attrs={'placeholder': 'e.g. 5 years'}),
            'proposed_phone': forms.TextInput(attrs={'placeholder': 'Updated phone'}),
            'proposed_photo': forms.ClearableFileInput(),
            'reason': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Why are you requesting this correction?',
            }),
        }

    def clean(self):
        cleaned = super().clean()
        changed = any([
            cleaned.get('proposed_title') and cleaned.get('proposed_title') != 'Select',
            cleaned.get('proposed_qualification') and cleaned.get('proposed_qualification') != 'Select',
            (cleaned.get('proposed_experience') or '').strip(),
            (cleaned.get('proposed_phone') or '').strip(),
            cleaned.get('proposed_photo'),
        ])
        if not changed:
            raise forms.ValidationError(
                'Update at least one of: title, qualification, experience, phone, or photo.'
            )
        return cleaned


class EmployForm(forms.ModelForm):
    e_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = employ_login
        fields = '__all__'
        widgets = {
            'e_fname': forms.TextInput(attrs={'placeholder': 'First name'}),
            'e_lname': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'e_email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'e_phone': forms.TextInput(attrs={'placeholder': 'Phone number'}),
            'qualification': forms.Select(),
            'experience': forms.TextInput(attrs={'placeholder': 'e.g. 2 years'}),
            'resume': forms.ClearableFileInput(),
            'e_username': forms.TextInput(attrs={
                'placeholder': 'Username',
                'autocomplete': 'username',
            }),
        }

    def clean_qualification(self):
        value = self.cleaned_data.get('qualification')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a qualification.')
        return value
