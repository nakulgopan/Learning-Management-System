from django.db import models

# Create your models here.
branch=(
    ('Select','Select'),
     ('EEE','Electrical & Electronics'),
    ('ME','Mechanical'),
    ('CSE', 'Computer Science'),
    ('CE','Civil Engineering '),
    ('EC','Electroncs')
)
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
    ('Exam Cell', 'Exam Cell'),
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
    
    class meta:
        db_table='Facultydb'
    def __str__(self):
        return f"{self.f_fname} {self.f_lname} - {self.f_branch}({self.Faculty_id})"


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
    
class cefacaulty(models.Model):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  
    
class csefacaulty(models.Model):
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

class ecefaculty(models.Model):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  
    
class mefaculty(models.Model):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  

class eeefaculty(models.Model):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  

class asfaculty(models.Model):
    images =models.FileField(upload_to='images/',null=True ,blank = True)
    Name=models.CharField(max_length=255)
    Position=models.CharField(max_length=255)
    Qualification = models.CharField(max_length=255)
    
    def __str__(self):
        return self.Name  