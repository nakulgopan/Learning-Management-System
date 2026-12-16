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


APPROVAL_FIELDS = [
    'approval_status', 'approval_hod_note', 'approval_principal_note', 'approval_admin_note',
    'registered_at',
    'hod_status', 'hod_by', 'hod_at',
    'principal_status', 'principal_by', 'principal_at',
    'admin_status', 'admin_by', 'admin_at',
    'education',   # edited through the edu_* table fields below
]


class FacultyForm(forms.ModelForm):
    extra_roles = forms.MultipleChoiceField(
        required=False, label='Additional roles', widget=forms.CheckboxSelectMultiple,
        choices=[(r, r) for r in (
            'Tutor', 'HoD', 'Principal', 'Vice Principal', 'Dean', 'IQAC Coordinator',
            'Placement Officer', 'Exam Cell Coordinator', 'Timetable Coordinator')],
    )
    f_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = faculty_login
        fields = '__all__'
        exclude = APPROVAL_FIELDS
        widgets = {
            'title': forms.Select(),
            'f_fname': forms.TextInput(attrs={'placeholder': 'First name'}),
            'f_lname': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'f_Dob': forms.TextInput(attrs={'placeholder': 'DD/MM/YYYY'}),
            'f_email': forms.EmailInput(attrs={
                'placeholder': f'name@{_college_email_domain()}',
            }),
            'f_phone': forms.TextInput(attrs={'placeholder': 'Phone number'}),
            'Faculty_id': forms.TextInput(attrs={'readonly': 'readonly'}),
            'join_date': forms.TextInput(attrs={
                'placeholder': 'DD/MM/YYYY',
                'inputmode': 'numeric',
            }),
            'employment': forms.Select(),
            'qualification': forms.Select(),
            'experience': forms.TextInput(attrs={'placeholder': 'e.g. 5 years'}),
            'role': forms.Select(),
            'special_responsibility': forms.Select(),
            'tutor_batch': forms.Select(),
            'dean_category': forms.Select(),
            'f_username': forms.TextInput(attrs={
                'placeholder': 'Username',
                'autocomplete': 'username',
            }),
        }

    def clean_f_email(self):
        return _validate_college_email(self.cleaned_data.get('f_email'))

    include_education = True   # the public registration form turns this off

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Faculty IDs are issued automatically and are never typed or edited by hand.
        if 'Faculty_id' in self.fields:
            self.fields['Faculty_id'].disabled = True
            self.fields['Faculty_id'].required = False
        if 'extra_roles' in self.fields and self.instance and self.instance.pk:
            self.initial['extra_roles'] = [r for r in (self.instance.extra_roles or '').split(',') if r]
        if 'tutor_batch' in self.fields:
            from djangoapp import batches
            self.fields['tutor_batch'].required = False
            choices = [('', 'Select batch')] + [(v, f'{t} batch') for v, t in batches.options()]
            # keep an older batch selectable if this tutor already has one
            have = getattr(self.instance, 'tutor_batch', '')
            if have and have not in dict(choices):
                choices.append((have, f'{batches.label(have)} batch'))
            self.fields['tutor_batch'].widget.choices = choices
        if 'dean_category' in self.fields:
            from djangoapp import batches
            self.fields['dean_category'].required = False
            self.fields['dean_category'].widget.choices = [('', 'Select category')] + list(batches.DEAN_CATEGORIES)
        if self.include_education:
            from djangoapp import education
            current = education.parse(getattr(self.instance, 'education', ''))
            for level, label in education.LEVELS:
                for field in education.FIELDS:
                    self.fields[education.field_name(level, field)] = forms.CharField(
                        required=False, initial=current[level][field],
                        widget=forms.TextInput(attrs={'placeholder': field.capitalize()}),
                    )

    def save(self, commit=True):
        from djangoapp.faculty_ids import ID_PATTERN, make_faculty_id
        instance = super().save(commit=False)
        if self.include_education:
            from djangoapp import education
            instance.education = education.dump(lambda name: self.cleaned_data.get(name))
        # If the branch changed, keep the number and update the department suffix.
        match = ID_PATTERN.match((instance.Faculty_id or '').strip().upper())
        if match and instance.f_branch and instance.f_branch != 'Select':
            instance.Faculty_id = make_faculty_id(int(match.group(1)), instance.f_branch)
        if commit:
            instance.save()
        return instance

    def clean_join_date(self):
        from djangoapp.faculty_ids import format_join_date
        value = format_join_date(self.cleaned_data.get('join_date'))
        if not value:
            raise forms.ValidationError('Enter the joining date as DD/MM/YYYY.')
        return value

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

    def clean(self):
        data = super().clean()
        if 'extra_roles' in self.fields:
            from djangoapp import roles as rolelib
            all_roles = rolelib.ordered([data.get('special_responsibility')] + list(data.get('extra_roles') or []))
            data['special_responsibility'] = all_roles[0] if all_roles else 'None'
            data['extra_roles'] = ','.join(all_roles[1:])
        else:
            all_roles = [data.get('special_responsibility')]
        if 'tutor_batch' in self.fields:
            if 'Tutor' in all_roles:
                if not data.get('tutor_batch'):
                    self.add_error('tutor_batch', 'Choose the batch this tutor looks after.')
            else:
                data['tutor_batch'] = ''
        if 'dean_category' in self.fields:
            if 'Dean' in all_roles:
                if not data.get('dean_category'):
                    self.add_error('dean_category', 'Choose the Dean category: UG, PG or Ph.D.')
            else:
                data['dean_category'] = ''
        return data

    def clean_f_branch(self):
        value = self.cleaned_data.get('f_branch')
        if value in (None, '', 'Select'):
            raise forms.ValidationError('Please select a branch.')
        return value

class FacultyRegistrationForm(FacultyForm):
    """Public registration: Faculty ID and username are generated, never typed."""

    include_education = False
    extra_roles = None   # remove the declared field (roles beyond the first are given by the admin / department)

    class Meta(FacultyForm.Meta):
        fields = '__all__'
        exclude = ['Faculty_id', 'f_username'] + APPROVAL_FIELDS + [
            'subjects_taught', 'journals', 'tutor_batch', 'dean_category', 'extra_roles',
        ]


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
