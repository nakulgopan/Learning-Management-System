from django.db import models

# Create your models here.
from djangoapp.departments import BRANCH_CHOICES

branch = BRANCH_CHOICES   # every department; defined in djangoapp/departments.py
Semester=(('0','Select'),
          ('1','S1'),
          ('2','S2'),
          ('3','S3'),
          ('4','S4'),
          ('5','S5'),
          ('6','S6'),
          ('7','S7'),
          ('8','S8'))

Att_choice =(('True','Present'),
             ('False','Absents'))

period = (('1','1'),
          ('2','2'),
          ('3','3'),
          ('4','4'),
          ('5','5'),
          ('6','6'))

employment_type = (
    ('Select', 'Select'),
    ('Permanent', 'Permanent'),
    ('Temporary', 'Temporary'),
    ('Contract', 'Contract'),
    ('Guest', 'Guest / Visiting'),
    ('Adhoc', 'Adhoc'),
)

faculty_role = (
    ('Select', 'Select'),
    ('Assistant Professor', 'Assistant Professor'),
    ('Associate Professor', 'Associate Professor'),
    ('Professor', 'Professor'),
    ('Lecturer', 'Lecturer'),
    ('Guest Faculty', 'Guest Faculty'),
    ('Lab Instructor', 'Lab Instructor'),
)

special_responsibility_choices = (
    ('None', 'None'),
    ('Tutor', 'Tutor'),
    ('HoD', 'HoD'),
    ('Principal', 'Principal'),
    ('Vice Principal', 'Vice Principal'),
    ('Dean', 'Dean'),
    ('IQAC Coordinator', 'IQAC Coordinator'),
    ('Placement Officer', 'Placement Officer'),
    ('Exam Cell Coordinator', 'Exam Cell Coordinator'),
    ('Timetable Coordinator', 'Timetable Coordinator'),
)

faculty_title_choices = (
    ('Select', 'Select'),
    ('Mr', 'Mr'),
    ('Ms', 'Ms'),
    ('Mrs', 'Mrs'),
    ('Dr', 'Dr'),
    ('Prof', 'Prof'),
)

qualification_choices = (
    ('Select', 'Select'),
    ('B.Tech', 'B.Tech'),
    ('B.E', 'B.E'),
    ('M.Tech', 'M.Tech'),
    ('M.E', 'M.E'),
    ('M.Sc', 'M.Sc'),
    ('MCA', 'MCA'),
    ('MBA', 'MBA'),
    ('Ph.D', 'Ph.D'),
    ('Other', 'Other'),
)

correction_status = (
    ('pending_hod', 'Pending HoD'),
    ('pending_principal', 'Pending Principal'),
    ('pending_admin', 'Pending Admin'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
)

APPLICATION_TYPES = (
    ('New ID Card', 'New ID Card'),
    ('Reissue / Duplicate ID Card', 'Reissue / Duplicate ID Card'),
    ('Bonafide Certificate', 'Bonafide Certificate'),
    ('Transfer Certificate (TC)', 'Transfer Certificate (TC)'),
    ('Conduct Certificate', 'Conduct Certificate'),
    ('Character Certificate', 'Character Certificate'),
    ('Study Certificate', 'Study Certificate'),
    ('Course Completion Certificate', 'Course Completion Certificate'),
    ('Provisional Certificate', 'Provisional Certificate'),
    ('Migration Certificate', 'Migration Certificate'),
    ('Duplicate Mark List / Grade Card', 'Duplicate Mark List / Grade Card'),
    ('Fee Receipt / Duplicate Receipt', 'Fee Receipt / Duplicate Receipt'),
    ('Fee Concession / Scholarship Letter', 'Fee Concession / Scholarship Letter'),
    ('Travel / Bus Concession', 'Travel / Bus Concession'),
    ('Library Card', 'Library Card'),
    ('Hostel Application', 'Hostel Application'),
    ('Leave Application', 'Leave Application'),
    ('No Objection Certificate (NOC)', 'No Objection Certificate (NOC)'),
    ('Industrial Visit / Internship Permission', 'Industrial Visit / Internship Permission'),
    ('Other', 'Other (specify)'),
)


registration_status = (
    ('pending_hod', 'Pending HoD approval'),
    ('pending_principal', 'Pending Principal approval'),
    ('pending_admin', 'Pending Admin approval'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
)


class student_login(models.Model):
    s_fname=models.CharField(max_length=50)
    s_lname=models.CharField(max_length=50)
    s_DOB=models.CharField(max_length=50)
    semail=models.EmailField(max_length=254,unique='True')
    sphone=models.CharField(max_length=50)
    adm_no=models.CharField(max_length=50)
    s_branch = models.CharField(max_length=6, choices=branch, default='Select')
    Semester=models.CharField(max_length=10, choices=Semester ,default='Select')
    picture=models.ImageField(upload_to='images/',blank=True,null=True) 
    univ_no=models.CharField(max_length=50)
    username=models.CharField(max_length=50,unique='True')
    s_password =models.CharField(max_length=50,unique='True')
    
    class meta:
        db_table='Studentdb'
    def __str__(self):
        return f"{self.s_fname} {self.s_lname}-{self.s_branch}-{self.univ_no}"
        
class faculty_login(models.Model):
    title = models.CharField(max_length=10, choices=faculty_title_choices, default='Select')
    f_fname=models.CharField(max_length=50)
    f_lname=models.CharField(max_length=50)
    f_Dob=models.CharField(max_length=50)
    f_email=models.EmailField(max_length=254,unique='True')
    f_phone=models.CharField(max_length=50)
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Faculty_id=models.CharField(max_length=20, unique=True)
    join_date=models.CharField(max_length=20)
    f_branch = models.CharField(max_length=6, choices=branch, default='Select')
    employment = models.CharField(max_length=20, choices=employment_type, default='Select')
    qualification = models.CharField(max_length=20, choices=qualification_choices, default='Select')
    experience = models.CharField(max_length=30, blank=True, default='')
    f_username=models.CharField(max_length=50,unique='True')
    f_password =models.CharField(max_length=50,unique='True')
    role = models.CharField(max_length=40, choices=faculty_role, default='Select')
    special_responsibility = models.CharField(
        max_length=40,
        choices=special_responsibility_choices,
        default='None',
    )
    # For the Tutor role: the year the tutor's 4-year batch was admitted (e.g. "2023" = 2023-2027 batch).
    tutor_batch = models.CharField(max_length=4, blank=True, default='')
    # For the Dean role: which programme level the Dean looks after (UG / PG / PhD); one Dean per level.
    dean_category = models.CharField(max_length=3, blank=True, default='')
    # A faculty member can hold several roles: the main one is special_responsibility, any others are listed here (comma separated).
    extra_roles = models.CharField(max_length=300, blank=True, default='')
    # New registrations go HoD -> Principal -> Admin before the account can sign in.
    # Existing accounts default to approved.
    approval_status = models.CharField(max_length=20, choices=registration_status, default='approved')
    approval_hod_note = models.CharField(max_length=255, blank=True, default='')
    approval_principal_note = models.CharField(max_length=255, blank=True, default='')
    approval_admin_note = models.CharField(max_length=255, blank=True, default='')
    # Approval history: per-stage decision ('approved' / 'rejected' / 'skipped'), who and when.
    registered_at = models.DateTimeField(null=True, blank=True)
    hod_status = models.CharField(max_length=12, blank=True, default='')
    hod_by = models.CharField(max_length=120, blank=True, default='')
    hod_at = models.DateTimeField(null=True, blank=True)
    principal_status = models.CharField(max_length=12, blank=True, default='')
    principal_by = models.CharField(max_length=120, blank=True, default='')
    principal_at = models.DateTimeField(null=True, blank=True)
    admin_status = models.CharField(max_length=12, blank=True, default='')
    admin_by = models.CharField(max_length=120, blank=True, default='')
    admin_at = models.DateTimeField(null=True, blank=True)
    # Profile details shown when the photo is clicked on the department faculty page.
    education = models.TextField(blank=True, default='')   # JSON, see djangoapp/education.py
    subjects_taught = models.TextField(blank=True, default='')
    journals = models.TextField(blank=True, default='')

    @property
    def all_roles(self):
        main = (self.special_responsibility or 'None')
        roles = [] if main == 'None' else [main]
        roles += [r for r in (self.extra_roles or '').split(',') if r and r not in roles]
        return roles

    def has_role(self, role):
        return role in self.all_roles

    @property
    def is_hod(self):
        return self.has_role('HoD')

    @property
    def is_principal(self):
        return self.has_role('Principal')

    @property
    def roles_text(self):
        return ', '.join(self.all_roles)

    @property
    def education_rows(self):
        from djangoapp import education
        return education.rows(self.education)

    @property
    def education_form_rows(self):
        from djangoapp import education
        return education.form_rows(self.education)

    class meta:
        db_table='Facultydb'

    @property
    def approval_steps(self):
        """HoD -> Principal -> Admin history for the registration, for display."""
        steps = []
        for key, role in (('hod', 'HoD'), ('principal', 'Principal'), ('admin', 'Admin')):
            decision = getattr(self, f'{key}_status')
            if decision == 'approved':
                label, css = 'Approved', 'ok'
            elif decision == 'rejected':
                label, css = 'Rejected', 'bad'
            elif decision == 'skipped':
                label, css = 'Skipped', 'skip'
            elif self.approval_status == f'pending_{key}':
                label, css = 'Pending', 'wait'
            elif self.approval_status == 'approved':
                label, css = 'Approved', 'ok'      # accounts created before the approval flow
            elif self.approval_status == 'rejected':
                label, css = 'Not reached', 'skip'
            else:
                label, css = 'Waiting', 'idle'
            steps.append({
                'role': role, 'label': label, 'css': css,
                'by': getattr(self, f'{key}_by'),
                'at': getattr(self, f'{key}_at'),
                'note': getattr(self, f'approval_{key}_note'),
            })
        return steps

    @property
    def id_issued(self):
        return not (self.Faculty_id or '').startswith('PENDING-')

    @property
    def display_id(self):
        return self.Faculty_id if self.id_issued else 'Not issued yet'

    def __str__(self):
        return f"{self.f_fname} {self.f_lname} - {self.f_branch}({self.display_id})"


class SuperAdminConfig(models.Model):
    secret_key = models.CharField(max_length=128)
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=50)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'superadmin_config'

    @classmethod
    def get_solo(cls):
        from django.conf import settings
        obj = cls.objects.first()
        if obj:
            return obj
        return cls.objects.create(
            secret_key=getattr(settings, 'SUPERADMIN_DEFAULT_SECRET', 'GEC-SUPER-2024'),
            username=getattr(settings, 'SUPERADMIN_DEFAULT_USERNAME', 'superadmin'),
            password=getattr(settings, 'SUPERADMIN_DEFAULT_PASSWORD', 'super@123'),
        )


class FacultyProfileCorrection(models.Model):
    """Staff photo/qualification corrections: HoD → Principal → Admin."""
    faculty = models.ForeignKey(
        faculty_login,
        on_delete=models.CASCADE,
        related_name='profile_corrections',
    )
    proposed_title = models.CharField(max_length=10, choices=faculty_title_choices, blank=True, default='')
    proposed_qualification = models.CharField(max_length=20, choices=qualification_choices, blank=True, default='')
    proposed_experience = models.CharField(max_length=30, blank=True, default='')
    proposed_phone = models.CharField(max_length=50, blank=True, default='')
    proposed_photo = models.FileField(upload_to='images/corrections/', null=True, blank=True)
    reason = models.TextField(blank=True, default='')
    status = models.CharField(max_length=30, choices=correction_status, default='pending_hod')
    hod_note = models.CharField(max_length=255, blank=True, default='')
    principal_note = models.CharField(max_length=255, blank=True, default='')
    admin_note = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Correction · {self.faculty} · {self.status}"


class Notice(models.Model):
    title = models.CharField(max_length=255)
    pdf_file = models.FileField(upload_to='pdfs/', null=True, blank=True)  # Store the PDF
    apply_link = models.URLField(null=True, blank=True)  # Store the apply now link
    is_employment = models.BooleanField(default=False)  # Show Apply only for job openings

    class meta:
        db_table='noticetable'


class employ_login(models.Model):
    """Job applicant account for the Employment Portal."""
    e_fname = models.CharField(max_length=50)
    e_lname = models.CharField(max_length=50)
    e_email = models.EmailField(max_length=254, unique=True)
    e_phone = models.CharField(max_length=50)
    qualification = models.CharField(max_length=20, choices=qualification_choices, default='Select')
    experience = models.CharField(max_length=50, blank=True, default='')
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    e_username = models.CharField(max_length=50, unique=True)
    e_password = models.CharField(max_length=50)

    class Meta:
        db_table = 'Employdb'

    def __str__(self):
        return f"{self.e_fname} {self.e_lname} ({self.e_username})"


class JobApplication(models.Model):
    applicant = models.ForeignKey(
        employ_login,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    notice = models.ForeignKey(
        Notice,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='submitted')

    class Meta:
        db_table = 'job_application'
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.applicant} → {self.notice.title}"

class gallery(models.Model):
    title=models.CharField(max_length=255)
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    video = models.FileField(upload_to='videos/',null=True, blank=True)
    Description=models.CharField(max_length=500)
    
    class meta:
        db_table='gallerydb'

class Folder(models.Model):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        db_table = 'folder_table' 

    def __str__(self):
        return self.name  

class File(models.Model):
    folder = models.ForeignKey(Folder, on_delete=models.CASCADE, related_name='files')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    video = models.FileField(upload_to='videos/', blank=True, null=True)

    class Meta:
        db_table = 'file_table'
    
class StaffProfileDetails(models.Model):
    """Extra profile details shown when a faculty photo is clicked."""
    education = models.TextField(blank=True, default='')   # JSON, see djangoapp/education.py
    subjects_taught = models.TextField(blank=True, default='')
    journals = models.TextField(blank=True, default='')
    # DD/MM/YYYY; used to order staff by seniority on the department page.
    join_date = models.CharField(max_length=20, blank=True, default='')

    class Meta:
        abstract = True

    @property
    def education_rows(self):
        from djangoapp import education
        return education.rows(self.education)

    @property
    def education_form_rows(self):
        from djangoapp import education
        return education.form_rows(self.education)


class cefacaulty(StaffProfileDetails):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  
    
class csefacaulty(StaffProfileDetails):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  
    

class course(models.Model):
    Branch = models.CharField(max_length=6, choices=branch, default='Select')  
    Semester = models.CharField(max_length=10, choices=Semester ,default='Select')
    Course_1= models.CharField(max_length=255)
    Course_2= models.CharField(max_length=255)
    Course_3= models.CharField(max_length=255)
    Course_4= models.CharField(max_length=255)
    Course_5= models.CharField(max_length=255)
    
    def __str__(self):
        return f"{self.Branch} -{self.Semester}"

class courseselected(models.Model):
    Courses = models.CharField(max_length=255)
    faculty = models.CharField(max_length=255)
    Branch = models.CharField(max_length=6, choices=branch, default='Select')  
    Semester = models.CharField(max_length=10, choices=Semester ,default='Select')
    
    def __str__(self):
        return self.faculty
    
    
class studentsubjects(models.Model):
    firstname = models.CharField(max_length=255)
    lastname = models.CharField(max_length=255)
    admission_no = models.CharField(max_length=255)
    university_no =  models.CharField(max_length=255)
    Branch = models.CharField(max_length=6, choices=branch, default='Select')  
    Semester = models.CharField(max_length=10, choices=Semester ,default='Select')
    Course_1= models.CharField(max_length=255)
    Course_2= models.CharField(max_length=255)
    Course_3= models.CharField(max_length=255)
    Course_4= models.CharField(max_length=255)
    Course_5= models.CharField(max_length=255)
    
    def __str__(self):
        return f"{self.firstname}{self.lastname}-{self.Semester}-{self.Branch}"
    
class application_form(models.Model):
    firstname = models.CharField(max_length=255)
    lastname = models.CharField(max_length=255)
    admission_no = models.CharField(max_length=255)
    university_no =  models.CharField(max_length=255)
    Branch = models.CharField(max_length=6, choices=branch, default='Select')  
    Tutor = models.ForeignKey(faculty_login, on_delete=models.CASCADE)
    HoD = models.CharField(max_length=255)
    Principal = models.CharField(max_length=255)
    Subject = models.CharField(max_length=500)
    Details = models.CharField(max_length=1500)
    Semester =models.CharField(max_length=10, choices=Semester ,default='Select')
    
    def __str__(self):
        return f"{self.firstname}{self.lastname}- {self.Semester}-{self.Branch}"


class tutorapprovalform(models.Model):
    Studentname=models.CharField(max_length=255)
    admission_no = models.CharField(max_length=255)
    university_no =  models.CharField(max_length=255)
    Branch = models.CharField(max_length=6, choices=branch, default='Select')  
    Subject = models.CharField(max_length=500)
    Details = models.CharField(max_length=1500)
    Semester =models.CharField(max_length=10, choices=Semester ,default='Select')
    HoD = models.ForeignKey(faculty_login, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.Studentname}-{self.Semester}-{self.Branch}"

class HoDapproval(models.Model):
    Studentname=models.CharField(max_length=255)
    admission_no = models.CharField(max_length=255)
    university_no =  models.CharField(max_length=255)
    Branch = models.CharField(max_length=6, choices=branch, default='Select')  
    Subject = models.CharField(max_length=500)
    Details = models.CharField(max_length=1500)
    Semester =models.CharField(max_length=10, choices=Semester ,default='Select')
    Tutor =  models.CharField(max_length=255)
    
    def __str__(self):
        return f"{self.Studentname}-{self.Semester}-{self.Branch}-{self.Tutor}"
    
class attendance_faculty(models.Model):
    Branch = models.CharField(max_length=6, choices=branch, default='Select') 
    Semester = models.CharField(max_length=6, choices=branch, default='Select') 
    Subject = models.CharField(max_length=500)
    Student_name = models.CharField(max_length=255)
    Register_no =models.CharField(max_length =255)
    Period = models.CharField(max_length=6, choices = period, default='select')
    Date = models.DateField()
    Attendance = models.CharField(max_length=6, choices=Att_choice, default='Select') 
    
    def __str__(self):
        return f"{self.Student_name}-{self.Semester}-{self.Branch}"

class ecefaculty(StaffProfileDetails):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  
    
class mefaculty(StaffProfileDetails):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  

class eeefaculty(StaffProfileDetails):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  

class asfaculty(StaffProfileDetails):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  

class DeskMessage(models.Model):
    """Principal's Desk / HoD's Desk message published from the admin portal."""
    # 'principal' or a department code: CSE, CE, EC, EEE, ME, AS
    desk = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    designation = models.CharField(max_length=255, blank=True, default='')
    message = models.TextField(blank=True, default='')
    photo = models.FileField(upload_to='images/', null=True, blank=True)
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.desk}: {self.name}"


class DeptStaff(StaffProfileDetails):
    """Faculty profile shown on a department page (departments without their own staff table)."""
    dept = models.CharField(max_length=6)
    images = models.FileField(upload_to='images/', null=True, blank=True)
    Name = models.CharField(max_length=255)
    Position = models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255, blank=True, default='')

    def __str__(self):
        return f"{self.Name} ({self.dept})"


PROGRAMME_LEVELS = (('UG', 'UG (Undergraduate)'), ('PG', 'PG (Postgraduate)'), ('PHD', 'Ph.D. (Research)'))


class Programme(models.Model):
    """A UG or PG programme offered by a department."""
    dept_code = models.CharField(max_length=6)          # main department
    shared_depts = models.CharField(max_length=80, blank=True, default='')   # other departments, e.g. "EC,EIE"
    level = models.CharField(max_length=3, choices=PROGRAMME_LEVELS, default='UG')
    name = models.CharField(max_length=255)
    duration = models.CharField(max_length=40, blank=True, default='')
    intake = models.CharField(max_length=40, blank=True, default='')
    description = models.TextField(blank=True, default='')
    subjects = models.TextField(blank=True, default='')   # one per line
    syllabus = models.FileField(upload_to='syllabus/', blank=True, null=True)   # syllabus PDF
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    @property
    def level_label(self):
        return 'Ph.D.' if self.level == 'PHD' else self.level

    @property
    def shared_codes(self):
        return [c.strip() for c in (self.shared_depts or '').split(',') if c.strip()]

    @property
    def dept_codes(self):
        """Every department that offers this programme (main department first)."""
        return [self.dept_code] + [c for c in self.shared_codes if c != self.dept_code]

    @classmethod
    def for_dept(cls, code):
        """Programmes offered by a department, including ones shared with other departments."""
        return [p for p in cls.objects.all() if code in p.dept_codes]

    @property
    def subject_list(self):
        return [s.strip() for s in (self.subjects or '').splitlines() if s.strip()]

    def __str__(self):
        return f"{self.level} · {self.name} ({', '.join(self.dept_codes)})"


class PortalAccount(models.Model):
    """Login for a department office or the Exam Cell (separate from the main college admin)."""
    ROLES = (('dept', 'Department'), ('exam', 'Exam Cell'))
    role = models.CharField(max_length=5, choices=ROLES)
    dept_code = models.CharField(max_length=6, blank=True, default='')   # empty for the Exam Cell
    username = models.CharField(max_length=50, unique=True)
    password_hash = models.CharField(max_length=200)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_role_display()} {self.dept_code} ({self.username})"


class DutyAssignment(models.Model):
    """A duty given to a faculty member by a department office or by the Exam Cell."""
    SCOPES = (('dept', 'Department duty'), ('exam', 'Exam duty'))
    scope = models.CharField(max_length=5, choices=SCOPES, default='dept')
    dept_code = models.CharField(max_length=6, blank=True, default='')
    faculty_name = models.CharField(max_length=150)
    faculty_email = models.CharField(max_length=254, blank=True, default='')
    title = models.CharField(max_length=200)
    duty_date = models.DateField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True, default='')
    details = models.TextField(blank=True, default='')
    assigned_by = models.CharField(max_length=80, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.faculty_name}"


class DeptActivity(models.Model):
    """A departmental activity / event shown on the department's public Events page."""
    CATEGORIES = (('workshop', 'Workshop'), ('talk', 'Technical talk'), ('seminar', 'Seminar'),
                  ('visit', 'Industrial visit'), ('competition', 'Competition'), ('other', 'Other'))
    dept_code = models.CharField(max_length=6)
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=12, choices=CATEGORIES, default='other')
    activity_date = models.DateField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True, default='')
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-activity_date', '-created_at']

    def __str__(self):
        return f"{self.dept_code}: {self.title}"


class LoginSecret(models.Model):
    """The secret key that must be entered before the Admin / Department / Exam Cell login forms are shown."""
    key_hash = models.CharField(max_length=200)
    # Encrypted copy so the Principal can look the key up if it is forgotten.
    key_cipher = models.TextField(blank=True, default='')
    updated_at = models.DateTimeField(auto_now=True)

    @staticmethod
    def _fernet():
        import base64, hashlib
        from cryptography.fernet import Fernet
        from django.conf import settings
        return Fernet(base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest()))

    def set_key(self, raw):
        from django.contrib.auth.hashers import make_password
        self.key_hash = make_password(raw)
        self.key_cipher = self._fernet().encrypt(raw.encode()).decode()
        self.save()

    def reveal(self):
        """The current key, or '' if it was set before keys were stored (then it must be regenerated)."""
        if not self.key_cipher:
            return ''
        try:
            return self._fernet().decrypt(self.key_cipher.encode()).decode()
        except Exception:
            return ''

    @classmethod
    def get_solo(cls):
        from django.conf import settings
        obj = cls.objects.first()
        if obj:
            return obj
        obj = cls(key_hash='')
        obj.set_key(getattr(settings, 'PORTAL_LOGIN_DEFAULT_KEY', 'GEC-LOGIN-2026'))
        return obj


class PlacementActivity(models.Model):
    """A placement drive / training / achievement added by a department, shown on its public Placement page."""
    KINDS = (('drive', 'Campus drive'), ('training', 'Placement training'), ('offer', 'Offer / selection'),
             ('internship', 'Internship'), ('other', 'Other'))
    dept_code = models.CharField(max_length=6)
    kind = models.CharField(max_length=12, choices=KINDS, default='drive')
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=150, blank=True, default='')
    activity_date = models.DateField(null=True, blank=True)
    roles = models.CharField(max_length=200, blank=True, default='')
    package = models.CharField(max_length=80, blank=True, default='')
    students_selected = models.PositiveIntegerField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True, default='')
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-activity_date', '-created_at']

    def __str__(self):
        return f"{self.dept_code}: {self.title}"


class PrincipalAccess(models.Model):
    """Access code the Principal must enter (or replace with a fingerprint) to open the secret-keys page."""
    owner = models.CharField(max_length=150, unique=True)  # faculty_login.f_username
    pin_hash = models.CharField(max_length=200)
    failed = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)


class BiometricCredential(models.Model):
    """A fingerprint / device-unlock passkey (WebAuthn) enrolled by the Principal."""
    owner = models.CharField(max_length=150)  # faculty_login.f_username
    credential_id = models.CharField(max_length=600, unique=True)
    public_key = models.TextField()
    sign_count = models.PositiveIntegerField(default=0)
    label = models.CharField(max_length=80, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']


