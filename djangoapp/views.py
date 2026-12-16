import secrets
import string
from copy import error
from djangoapp import education as education_helpers
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template import loader
from djangoapp.models import (
    APPLICATION_TYPES,
    DeptStaff,
    DeskMessage,
    Programme,
    FacultyProfileCorrection,
    Folder,
    JobApplication,
    Notice,
    SuperAdminConfig,
    application_form,
    asfaculty,
    cefacaulty,
    course,
    csefacaulty,
    ecefaculty,
    eeefaculty,
    employ_login,
    faculty_login,
    student_login,
    gallery,
    File,
    courseselected,
    mefaculty,
    studentsubjects,
)

from djangoapp.department_content import content_for
from djangoapp.departments import (
    BY_CODE as DEPT_BY_CODE,
    BY_SLUG as DEPT_BY_SLUG,
    DEPARTMENTS,
    DEPT_BRANCH_CODES,
    department_url,
)


class _DeptStaffAdapter:
    """Lets departments that share the DeptStaff table behave like a per-department model."""

    class _Manager:
        def __init__(self, code):
            self.code = code

        def all(self):
            return DeptStaff.objects.filter(dept=self.code)

        def filter(self, *args, **kwargs):
            return DeptStaff.objects.filter(*args, dept=self.code, **kwargs)

    def __init__(self, code):
        self.code = code
        self.objects = self._Manager(code)
        self.__name__ = f'DeptStaff[{code}]'

    def __call__(self, **kwargs):
        return DeptStaff(dept=self.code, **kwargs)


# Departments that already had their own staff table keep using it.
_LEGACY_STAFF_MODELS = {
    'CSE': csefacaulty, 'CE': cefacaulty, 'EC': ecefaculty,
    'EEE': eeefaculty, 'ME': mefaculty, 'AS': asfaculty,
}
DEPT_FACULTY_MODELS = {
    d['code']: (d['name'], _LEGACY_STAFF_MODELS.get(d['code']) or _DeptStaffAdapter(d['code']))
    for d in DEPARTMENTS
}

# Shown on every department page when no registered Principal account exists.
DEFAULT_PRINCIPAL = {
    'Name': 'Dr. Priyadarshini N.',
    'Position': 'Principal',
    'Qualification': 'Ph.D',
    'photo': 'my_apps/images/Gemini_Generated_Image_ac67zbac67zbac67.jpg',
}


# HoD profiles already published on department HoD pages; used when no registered
# faculty account carries the HoD responsibility for that branch.
DEFAULT_HODS = {
    'CSE': {
        'Name': 'Dr. Mallika Vasudev',
        'Position': 'Head of Department',
        'Qualification': 'Associate Professor',
        'photo': 'images/csehod_Q18Lrf3.jpg',
    },
}


def _published_desk(key):
    """Published Principal/HoD desk message for 'principal' or a dept code (or None)."""
    return DeskMessage.objects.filter(desk=key, is_published=True).first()


def _position_rank(position):
    """Seniority of a position title (lower = listed first)."""
    p = (position or '').lower()
    if 'principal' in p:
        return 0
    if 'head of' in p or 'hod' in p:
        return 1
    if 'associate' in p:
        return 3
    if 'assistant' in p:
        return 4
    if 'professor' in p:
        return 2
    if 'lecturer' in p:
        return 5
    if 'guest' in p:
        return 6
    if 'instructor' in p or 'lab' in p:
        return 7
    return 8


def staff_sort_key(entry):
    """Order by position first, then by joining date (earliest first), then name."""
    from datetime import date
    from djangoapp.faculty_ids import parse_join_date
    joined = parse_join_date(getattr(entry, 'join_date', '')) or date.max
    return (_position_rank(getattr(entry, 'Position', '')), joined,
            (getattr(entry, 'Name', '') or '').lower())


def _dept_staff_with_leaders(model, dept_code):
    """Department staff list with the Principal and the department HoD pinned first."""
    from types import SimpleNamespace
    from django.templatetags.static import static

    staff = list(model.objects.all())
    existing = ' '.join((s.Name or '').lower() for s in staff)

    def _photo(account):
        if account is not None and account.images:
            return account.images
        return None

    def _qualification(account):
        q = getattr(account, 'qualification', '') or ''
        return '' if q == 'Select' else q

    def _full_name(account):
        title = (getattr(account, 'title', '') or '').strip()
        base = f'{account.f_fname} {account.f_lname}'.strip()
        if title and title != 'Select':
            return f'{title}{"" if title.endswith(".") else "."} {base}'
        return base

    def _details(account):
        keys = ('education', 'subjects_taught', 'journals', 'join_date')
        data = {k: (getattr(account, k, '') if account is not None else '') for k in keys}
        data['education_rows'] = account.education_rows if account is not None else []
        return data

    leaders = []

    # The Principal appears only in her own department (the branch on her account).
    from djangoapp import roles as _roles
    principal = _roles.first_with_role('Principal')
    if principal:
        if (DEPT_BRANCH_CODES.get(dept_code) == principal.f_branch
                and f'{principal.f_fname} {principal.f_lname}'.lower() not in existing):
            leaders.append(SimpleNamespace(
                Name=_full_name(principal), Position='Principal',
                Qualification=_qualification(principal), images=_photo(principal),
                **_details(principal),
            ))
    elif dept_code == 'CSE' and 'priyadarshini' not in existing:
        leaders.append(SimpleNamespace(
            Name=DEFAULT_PRINCIPAL['Name'],
            Position=DEFAULT_PRINCIPAL['Position'],
            Qualification=DEFAULT_PRINCIPAL['Qualification'],
            images=SimpleNamespace(url=static(DEFAULT_PRINCIPAL['photo'])),
            **_details(None),
        ))

    branch = DEPT_BRANCH_CODES.get(dept_code)
    if branch:
        registered_hods = _roles.with_role('HoD', f_branch=branch)
        for hod in registered_hods:
            if f'{hod.f_fname} {hod.f_lname}'.lower() in existing:
                continue
            leaders.append(SimpleNamespace(
                Name=_full_name(hod), Position='Head of Department',
                Qualification=_qualification(hod), images=_photo(hod),
                **_details(hod),
            ))
        default_hod = DEFAULT_HODS.get(dept_code)
        if not registered_hods and default_hod:
            last_name = default_hod['Name'].split()[-1].lower()
            if last_name not in existing:
                leaders.append(SimpleNamespace(
                    Name=default_hod['Name'],
                    Position=default_hod['Position'],
                    Qualification=default_hod['Qualification'],
                    images=SimpleNamespace(
                        url=f"{settings.MEDIA_URL}{default_hod['photo']}"
                    ),
                    **_details(None),
                ))

    return sorted(leaders + staff, key=staff_sort_key)


from djangoapp.forms import (
    Attendanceform,
    EmployForm,
    FacultyForm,
    FacultyProfileCorrectionForm,
    FacultyRegistrationForm,
    StudentForm,
    Liveform,
    applicationform,
    selectedform,
    subject_form,
    tutorapproval_form,
)
from django.contrib import messages

#student_registration
def student(request):
    if request.session.get('username'):
        return redirect('studentdashboard')
    if request.method =="POST":
        form=StudentForm(request.POST,request.FILES)
        if form.is_valid():
            print('valid')
            try:
                form.save()
                print('Save')
                return redirect('studentlogin')
            except:
                pass
    else:
        form=StudentForm()
    
    return render(request,'studentlog.html',{'form':form})

#faculty_registration
REGISTRATION_STATUS_MESSAGES = {
    'pending_hod': 'Your registration is waiting for HoD approval.',
    'pending_principal': 'Your registration is waiting for Principal approval.',
    'pending_admin': 'Your registration is waiting for Admin approval.',
    'rejected': 'Your registration was rejected. Please contact the college office.',
}


def _record_step(target, key, decision, note, by):
    """Store one approval decision ('hod'/'principal'/'admin') in the history."""
    from django.utils import timezone
    setattr(target, f'{key}_status', decision)
    setattr(target, f'{key}_by', by)
    setattr(target, f'{key}_at', timezone.now())
    setattr(target, f'approval_{key}_note', note)


def _mark_skipped_steps(target):
    """Record the stages that are bypassed because nobody holds that role yet."""
    order = ['pending_hod', 'pending_principal', 'pending_admin']
    if target.approval_status not in order:
        return
    for key, stage in (('hod', 'pending_hod'), ('principal', 'pending_principal')):
        if order.index(stage) < order.index(target.approval_status) and not getattr(target, f'{key}_status'):
            setattr(target, f'{key}_status', 'skipped')


def _registration_stage_after(faculty, after='start'):
    """Next approval stage for a registration.

    * Staff of a department always go to the HoD of their own department first
      (whether or not that HoD has signed in yet), then Principal, then Admin.
    * A person registering as HoD needs only Principal and Admin approval.
    * A person registering as Principal needs only Admin approval.
    The Principal stage is skipped only while nobody holds the Principal role.
    """
    special = getattr(faculty, 'special_responsibility', '') or ''

    def _principal_exists():
        from djangoapp import roles as _roles
        return any(f.pk != faculty.pk for f in _roles.with_role('Principal'))

    if special == 'Principal':
        return 'pending_admin'
    if after == 'start':
        if special != 'HoD':
            return 'pending_hod'
        after = 'hod'
    if after == 'hod' and _principal_exists():
        return 'pending_principal'
    return 'pending_admin'


def faculty_secret(request):
    """Step 1 of faculty registration: staff must enter the secret key."""
    if request.session.get('f_username'):
        return redirect('facultydashboard')
    if request.method == 'GET':
        # Always ask for the key again, even if it was accepted earlier.
        request.session.pop('faculty_reg_ok', None)
    if request.method == 'POST':
        import secrets as _secrets
        entered = (request.POST.get('secret_key') or '').strip()
        expected = getattr(settings, 'FACULTY_REGISTER_SECRET', '')
        if expected and _secrets.compare_digest(entered.encode(), expected.encode()):
            request.session['faculty_reg_ok'] = True
            return redirect('Faculty')
        messages.error(request, 'Invalid secret key. Ask the college office for the registration key.')
    from djangoapp.biometric import bio_available
    return render(request, 'facultysecret.html', {'bio_available': bio_available()})


def Faculty(request):
    if request.session.get('f_username'):
        return redirect('facultydashboard')
    if not request.session.get('faculty_reg_ok'):
        return redirect('faculty_secret')
    if request.method =="POST":
        form = FacultyRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            from django.db import IntegrityError
            from djangoapp.faculty_ids import pending_faculty_id
            faculty = form.save(commit=False)
            # Login is by email; the username is just an internal unique key.
            faculty.f_username = faculty.f_email
            faculty.approval_status = _registration_stage_after(faculty, 'start')
            from django.utils import timezone
            faculty.registered_at = timezone.now()
            _mark_skipped_steps(faculty)
            saved = False
            for _ in range(5):
                # The real Faculty ID is issued only after the final (admin) approval.
                faculty.Faculty_id = pending_faculty_id()
                try:
                    faculty.save()
                    saved = True
                    break
                except IntegrityError:
                    continue
            if saved:
                request.session.pop('faculty_reg_ok', None)
                request.session['new_faculty'] = {
                    'name': f'{faculty.f_fname} {faculty.f_lname}'.strip(),
                    'email': faculty.f_email,
                    'status': faculty.approval_status,
                }
                return redirect('faculty_registered')
            messages.error(request, 'Could not complete registration. Please try again.')
    else:
        form = FacultyRegistrationForm()
    return render(request,'facultylog.html',{'form':form})


def faculty_registered(request):  # confirmation after a successful registration
    """Confirmation screen showing the auto-generated Faculty ID."""
    info = request.session.pop('new_faculty', None)
    if not info:
        return redirect('faclogin')
    info['status_message'] = REGISTRATION_STATUS_MESSAGES.get(info.get('status'), '')
    person = faculty_login.objects.filter(f_email=info.get('email')).first()
    info['steps'] = person.approval_steps if person else []
    return render(request, 'facultyregistered.html', info)

#student_loginpage
def studentlogin(request):
        if request.session.get('username'):
            return redirect('studentdashboard')
        if request.method == "POST":
            username = request.POST.get('username')
            password = request.POST.get('password')
            print(username)
            print(password)
            
            user = student_login.objects.filter(username=username, s_password=password).first()
            print(user)
            if user :
               request.session['s_fname'] = user.s_fname
               request.session['username'] = username
               return redirect('studentdashboard')
            else:
                messages.error(request, 'Username or password is incorrect')
        return render(request, 'stulogin.html')

#faculty_loginpage   
def faclogin(request):
        if request.session.get('f_username'):
            return redirect('facultydashboard')
        if request.method == "POST":
            email = (request.POST.get('email') or '').strip().lower()
            password = request.POST.get('password')

            user = faculty_login.objects.filter(f_email=email, f_password=password).first()
            if user and user.approval_status != 'approved':
                note = ''
                if user.approval_status == 'rejected':
                    note = (user.approval_admin_note or user.approval_principal_note
                            or user.approval_hod_note)
                text = REGISTRATION_STATUS_MESSAGES.get(
                    user.approval_status, 'Your account is not approved yet.')
                summary = ' · '.join(f"{s['role']}: {s['label']}" for s in user.approval_steps)
                messages.error(request, f'{text} {note} ({summary})'.replace('  ', ' ').strip())
            elif user:
               request.session['f_username'] = user.f_username
               request.session['f_fname'] = user.f_fname
               request.session['f_special'] = getattr(user, 'special_responsibility', 'None') or 'None'; request.session['f_roles'] = user.all_roles
               request.session['f_branch'] = user.f_branch
               return redirect('facultydashboard')
            else:
                messages.error(request,"Invalid email or password.")
        
        return render(request, 'faclogin.html')


#main_page
def index(request):
    if request.session.get('f_username'):
        return redirect('facultydashboard')
    if request.session.get('username'):
        return redirect('studentdashboard')
    return render(request, 'index.html')

#campus
def campus(request):
    return render(request,"campus.html")

#notices / employment openings (public view; apply needs login)
def notices(request):
    jobs = Notice.objects.all()
    e_username = request.session.get('e_username')
    applied_ids = set()
    if e_username:
        applicant = employ_login.objects.filter(e_username=e_username).first()
        if applicant:
            applied_ids = set(
                JobApplication.objects.filter(applicant=applicant).values_list('notice_id', flat=True)
            )
    return render(request, 'notices.html', {
        'jobs': jobs,
        'applied_ids': applied_ids,
        'e_logged_in': bool(e_username),
        'e_fname': request.session.get('e_fname', 'Applicant'),
    })


# employment registration
def employ_register(request):
    if request.session.get('e_username'):
        return redirect('notices')
    if request.method == 'POST':
        form = EmployForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created. Sign in to apply for jobs.')
            return redirect('employlogin')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = EmployForm()
    return render(request, 'employlog.html', {'form': form})


# employment login
def employ_login_view(request):
    if request.session.get('e_username'):
        return redirect('notices')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = employ_login.objects.filter(
            e_username=username, e_password=password
        ).first()
        if user:
            request.session['e_username'] = username
            request.session['e_fname'] = user.e_fname
            return redirect('notices')
        messages.error(request, 'Username or password is incorrect')
    return render(request, 'employlogin.html')


def employ_logout(request):
    for key in ('e_username', 'e_fname'):
        request.session.pop(key, None)
    messages.success(request, 'Signed out of Employment Portal.')
    return redirect('employlogin')


def employ_apply(request, pk):
    if not request.session.get('e_username'):
        return redirect('employlogin')
    applicant = employ_login.objects.filter(
        e_username=request.session.get('e_username')
    ).first()
    notice = get_object_or_404(Notice, pk=pk)
    if not getattr(notice, 'is_employment', False):
        messages.error(request, 'This notice is not open for online applications.')
        return redirect('notices')
    if not applicant:
        messages.error(request, 'Applicant account not found.')
        return redirect('employlogin')
    exists = JobApplication.objects.filter(applicant=applicant, notice=notice).first()
    if exists:
        messages.info(request, 'You already applied for this opening.')
    else:
        JobApplication.objects.create(applicant=applicant, notice=notice)
        messages.success(request, f'Application submitted for “{notice.title}”.')
    return redirect('notices')
#courses
def courses(request):
    return render(request,"courses.html")
#ugc
def ugc(request):
    return render(request,"UGC.html")
#collegeunion
def collegeunion(request):
    return render(request,"collegeunion.htm.html")
#ourcollege
def ourcollege(request):
    return render(request,"ourcollege.html")
#contactus
def contactus(request):
    return render(request,"contacts.html")
#gallery
def pics(request):
    files= gallery.objects.all()
    return render(request,'gallery.html',{'files':files})

#governing body

def governingbody(request):
    return render(request,"governingbody.html")

#PTA
def pta(request):
    return render(request,"pta.html")

# Administrative Staff (public)
def adminstaff(request):
    return render(request, 'adminstaff.html')

# College Committees (public)
def collegecommittee(request):
    return render(request, 'collegecommittee.html')

#principaldesk
def principaldesk(request):
    from djangoapp import roles as _roles
    principal = _roles.first_with_role('Principal')
    return render(request, "principaldesk.html", {
        'desk': _published_desk('principal'),
        'principal': principal,   # her account photo is used when no desk photo is published
    })

#liveclass
def file_list(request):
    # Fetch all folders and prefetch related files for better performance
    folders = Folder.objects.prefetch_related('files').all()

    # Organize files by their folder name
    folder_wise_files = {folder.name: folder.files.all() for folder in folders}

    return render(request, 'live_class.html', {'folder_wise_files': folder_wise_files})
    

def live_class_update(request):
    if request.method == "POST":
        form = Liveform(request.POST, request.FILES)  # Handle file uploads
        if form.is_valid():
            form.save()
            return redirect('/liveclass')  # Redirect to avoid duplicate form submission
    else:
        form = Liveform()

    return render(request, 'facultyliveclass.html', {'form': form,})

#dashboard_student
def studentdashboard(request):
    if 'username' in request.session:  # Check if user is logged in
        username = request.session.get('username')  # Get logged-in username
        
        try:
            user = student_login.objects.get(username=username)  # Fetch student details
        except student_login.DoesNotExist:
            return redirect('studentlogin')  # Redirect if user not found

        # Get image URL (if available) and first name
        profile_picture = user.picture.url if user.picture else None
        current_user = user.s_fname  

        context = {
            'current_user': current_user,
            'profile_picture': profile_picture
        }
        return render(request, 'student_dashboard.html', context)
    
    else:
        return redirect('studentlogin')

def logout(request):
    for key in ('username', 's_fname'):
        request.session.pop(key, None)
    return redirect('studentlogin')  


#dashboard_faculty

def facultydashboard(request):
    if 'f_username' in request.session:  # Corrected condition
       username = request.session.get('f_username')
       try:
           user=faculty_login.objects.get(f_username = username)
       except faculty_login.DoesNotExist:
           return redirect('faclogin')
       profile_picture= user.images.url if user.images else None
       current_user = user.f_fname
       from djangoapp.portal_views import duties_for_faculty
       # Roles can be changed by the admin / department office at any time.
       request.session['f_special'] = getattr(user, 'special_responsibility', 'None') or 'None'; request.session['f_roles'] = user.all_roles
       from djangoapp import batches as _batches
       context= {
           'current_user':current_user,
           'profile_picture':profile_picture,
           'tutor_batch_label': _batches.label(user.tutor_batch) if user.has_role('Tutor') else '',
           'dean_label': _batches.dean_label(user.dean_category) if user.has_role('Dean') else '', 'my_roles': user.all_roles,
           'duties': duties_for_faculty(user.f_email),
       }
       return render(request,'facultydashboard.html',context)
    else:
       return redirect('faclogin')
   
def logout_faculty(request):
    for key in ('f_username', 'f_fname', 'f_special', 'f_branch'):
        if key in request.session:
            del request.session[key]
    return redirect('/fac_login')
   
# Departments: every department (and every old sub-page URL) shows the single
# department_detail page.  The old per-section URLs go to the matching section page.
def _dept_redirect(code, anchor=''):
    def view(request):
        return redirect(department_url(DEPT_BY_CODE[code]) + anchor)
    return view


civilengineering = _dept_redirect('CE')
cse = _dept_redirect('CSE')
ece = _dept_redirect('EC')
eee = _dept_redirect('EEE')
Me_engineering = _dept_redirect('ME')
applied = _dept_redirect('AS')

csevission = _dept_redirect('CSE', 'vision/')
csehod = _dept_redirect('CSE', 'hod/')
csefaculty = _dept_redirect('CSE', 'faculty/')
csefacilities = _dept_redirect('CSE', 'facilities/')
csepublications = _dept_redirect('CSE')
cseplacement = _dept_redirect('CSE', 'placement/')
cseevents = _dept_redirect('CSE', 'events/')
cseclubs = _dept_redirect('CSE', 'events/')

cevission = _dept_redirect('CE', 'vision/')
cehod = _dept_redirect('CE', 'hod/')
cefaculty = _dept_redirect('CE', 'faculty/')
cefacilities = _dept_redirect('CE', 'facilities/')
cepublications = _dept_redirect('CE')
ceplacement = _dept_redirect('CE', 'placement/')
ceevents = _dept_redirect('CE', 'events/')
ceclubs = _dept_redirect('CE', 'events/')

ecevission = _dept_redirect('EC', 'vision/')
ecehod = _dept_redirect('EC', 'hod/')
ece_faculty = _dept_redirect('EC', 'faculty/')
ecefacilities = _dept_redirect('EC', 'facilities/')
ecepublications = _dept_redirect('EC')

eeevission = _dept_redirect('EEE', 'vision/')
eeehod = _dept_redirect('EEE', 'hod/')
eeefaculty_page = _dept_redirect('EEE', 'faculty/')
eeefacilities = _dept_redirect('EEE', 'facilities/')
eeepublications = _dept_redirect('EEE')
eeeplacement = _dept_redirect('EEE', 'placement/')
eeeevents = _dept_redirect('EEE', 'events/')
eeeclubs = _dept_redirect('EEE', 'events/')

def newsemester(request):
    
    username = request.session.get('username')
    
    if not username:
        return redirect('stulogin')
    try:
        user = student_login.objects.get(username=username)  
    except student_login.DoesNotExist:
        return redirect('stulogin')

    profile_picture = user.picture.url if user.picture else None
    current_user = user.s_fname
    # students=student_login.objects.get(username=username)
    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details':[user],
    }
   
    return render(request, "newsem_reg.html", context)

def semformupdate(request,username):
    try:
        students = student_login.objects.get(username=username)
    except student_login.DoesNotExist:
        return redirect('newsemester')

    if request.method == "POST":
        form = StudentForm(request.POST, instance=students)
        if form.is_valid():
            print("formvalid")
            try:
                form.save()
                print("Form saved successfully.")
                return redirect('/courseselection/')
            except Exception as e:
                print(f"Error saving form: {e}")
        else:
            print("Form is not valid:", form.errors)
    else:
        form = StudentForm(instance=students)  

    return render(request, 'newsem_reg.html', {'form': form})



#applicationof student
def application(request):
    username = request.session.get('username')
    
    if not username:
        return redirect('studentlogin')

    try:
        user = student_login.objects.get(username=username)
    except student_login.DoesNotExist:
        return redirect('studentlogin')

    if request.method == "POST":
        data = request.POST.copy()
        if data.get('Subject') == 'Other':
            custom = (data.get('other_subject') or '').strip()
            if not custom:
                messages.error(request, 'Please specify the application type.')
                return redirect('/applicationform/')
            data['Subject'] = custom
        form = applicationform(data)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, f'Application for “{data["Subject"]}” submitted.')
                return redirect('/applicationform/')
            except Exception as e:
                print(f"Error saving form: {e}")
                messages.error(request, 'Could not submit the application. Try again.')
        else:
            print("Form is not valid:", form.errors)
            messages.error(request, 'Please check the form and try again.')
    else:
        form = applicationform()  
        
    app = application_form.objects.filter(university_no=user.univ_no)
    profile_picture = user.picture.url if user.picture else None
    current_user = user.s_fname
    # Roles come from "Faculty roles" (admin / department office); tutors and HoD are the student's own branch.
    approved = faculty_login.objects.filter(approval_status='approved')
    from djangoapp import roles as _roles
    tutors = _roles.with_role('Tutor', f_branch=user.s_branch)
    # A student's tutor is the tutor of their batch (admission year); tutors with no batch set still show.
    from djangoapp import batches as _batches
    year = _batches.student_year(user)
    if year:
        tutors = [t for t in tutors if t.tutor_batch in (year, '')]
    hods = _roles.with_role('HoD', f_branch=user.s_branch)
    principals = _roles.with_role('Principal')


    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details': [user],
        'tutors': tutors,
        'hods': hods,
        'principals': principals,
        'form': form,
        'app':app,
        'application_types': APPLICATION_TYPES,
    }
    return render(request, "applicationform_stu.html", context)


#studentcourseselection
def courseselection(request):
    
    username = request.session.get('username')
   
    if not username:
        return redirect('courseselection')

    try:
        user = student_login.objects.get(username=username)
        print(user.Semester,user.s_branch)
        
    except student_login.DoesNotExist:
        return redirect('courseselection')
    x = studentsubjects.objects.filter(Semester=user.Semester, university_no=user.univ_no).first()
    showcourses = courseselected.objects.filter(Semester=user.Semester, Branch=user.s_branch)
    
    profile_picture = user.picture.url if user.picture else None
    current_user = user.s_fname
    
    # Filtering courses based on category and branch
    Course_1 = course.objects.filter(Branch=user.s_branch,Semester=user.Semester)
    Course_2 = course.objects.filter(Branch=user.s_branch,Semester=user.Semester)
    Course_3 = course.objects.filter(Branch=user.s_branch,Semester=user.Semester)  
    Course_4 = course.objects.filter(Branch=user.s_branch,Semester=user.Semester)
    Course_5 = course.objects.filter(Branch=user.s_branch,Semester=user.Semester)

    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details': [user],
        'Course_1': Course_1,
        'Course_2': Course_2,
        'Course_3': Course_3,
        'Course_4': Course_4,
        'Course_5': Course_5,
        'showcourses': showcourses,
        # 'subjects':subjects
       
       
    }

    return render(request, "courseselection.html", context)

def cousre_update(request, username):
    username = request.session.get('username')

    if not username:
        return redirect('stulogin')

    try:
        students = student_login.objects.get(username=username)
    except student_login.DoesNotExist:
        return redirect('stulogin')
    student_subjects = studentsubjects.objects.filter(
        university_no=students.univ_no,
        Semester=students.Semester
    ).first()

    if not student_subjects:
        student_subjects = studentsubjects(
            firstname=students.s_fname,
            lastname=students.s_lname,
            admission_no=students.adm_no,
            university_no=students.univ_no,
            Branch=students.s_branch,
            Semester=students.Semester
        )

    # ✅ Use student_subjects in the form, not students
    if request.method == "POST":
        form = subject_form(request.POST, instance=student_subjects)
        if form.is_valid():
            print("formvalid")
            try:
                saved = form.save()
                print(vars(saved))  # ✅ Now shows Course_1 to Course_5
                print("Form saved successfully.")
                return redirect('/courseselection/')
            except Exception as e:
                print(f"Error saving form: {e}")
        else:
            print("Form is not valid:", form.errors)
    else:
        form = subject_form(instance=student_subjects)  # ✅ Same fix for GET
    
    fetchcourse = studentsubjects.objects.get(Semester = student_subjects.Semester, university_no = student_subjects.university_no)

    # Keep everything else as-is
    all_courses = courseselected.objects.filter(Branch=students.s_branch, Semester=students.Semester)
    Course_1 = course.objects.filter(Branch=students.s_branch, Semester=students.Semester)
    Course_2 = course.objects.filter(Branch=students.s_branch, Semester=students.Semester)
    Course_3 = course.objects.filter(Branch=students.s_branch, Semester=students.Semester)  
    Course_4 = course.objects.filter(Branch=students.s_branch, Semester=students.Semester)
    Course_5 = course.objects.filter(Branch=students.s_branch, Semester=students.Semester)

    context = {
        'current_user': students.s_fname,
        'profile_picture': students.picture.url if students.picture else None,
        'details': [students],
        'courses': all_courses,
        'showcourses': courseselected.objects.filter(Semester=students.Semester, Branch=students.s_branch),
        'form': form,
        'Course_1': Course_1,
        'Course_2': Course_2,
        'Course_3': Course_3,
        'Course_4': Course_4,
        'Course_5': Course_5,
        'fetchcourse':fetchcourse
    }

    return render(request, 'courseselection.html', context)

    
#facultycourse
def facultycourse(request):
    if 'f_username' not in request.session:
        return redirect('faclogin')

    username = request.session.get('f_username')
    try:
        user = faculty_login.objects.get(f_username=username)
    except faculty_login.DoesNotExist:
        return redirect('faclogin')

    # Handle form submission
    if request.method == "POST":
        form = selectedform(request.POST)
        if form.is_valid():
            print(user)
            try:
                instance = form.save(commit=False)
                instance.faculty = user  # assuming the model has a `faculty` field
                instance.save()
                print(user, "saved")
                return redirect('/facultycourseselection/')
            except Exception as e:
                print("Error saving form:", e)
        else:
            print("Form is not valid:", form.errors)
    else:
        form = selectedform()
    username = request.session.get('f_username')
    showcourses = courseselected.objects.filter(faculty = user).values()
   
    print(showcourses)
    profile_picture = user.images.url if user.images else None
    current_user = user.f_fname

    # Course lists (you could combine this if needed)
    Courses = course.objects.filter(Branch = user.f_branch)
   
    

    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details': [user],
        'Courses': Courses,
        'form': form,
        'showcourses': showcourses
       
    }

    return render(request, "facultycourse.html", context)


def tutorapproval(request):
    if 'f_username' not in request.session:
        return redirect('faclogin')

    username = request.session.get('f_username')
    try:
        user = faculty_login.objects.get(f_username=username)
    except faculty_login.DoesNotExist:
        return redirect('faclogin')

    # Handle form submission
    if request.method == "POST":
        form = tutorapproval_form(request.POST)
        if form.is_valid():
            print("Error saving form:", e)
            try:
                instance = form.save(commit=False)
                instance.faculty = user  # assuming the model has a `faculty` field
                instance.save()
                print(user, "saved")
                return redirect('/admin/')
            except Exception as e:
                print("Error saving form:", e)
        else:
            print("Form is not valid:", form.errors)
    else:
        form = tutorapproval_form()
    username = request.session.get('f_username')
    showapplications = application_form.objects.filter(Branch = user.f_branch,Tutor= user)
    print(showapplications)
    profile_picture = user.images.url if user.images else None
    current_user = user.f_fname
    
    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details': [user],
        'form': form,
        'showapplications': showapplications,
       
    }

    return render(request, "applicationapproval.html", context)

#attendace faculty

# def attendance_faculty(request):
    # if 'f_username' not in request.session:
    #     return redirect('faclogin')

    # username = request.session.get('f_username')
    # try:
    #     user = faculty_login.objects.get(f_username=username)
    # except faculty_login.DoesNotExist:
    #     return redirect('faclogin')
    # if request.method == "POST":
    #     form = Attendanceform(request.POST)
    #     if form.is_valid():
    #         print("Error saving form:", e)
    #         try:
    #             instance = form.save(commit=False)
    #             instance.faculty = user  # assuming the model has a `faculty` field
    #             instance.save()
    #             print("Attendance marked")
    #             return redirect('/admin/')
    #         except Exception as e:
    #             print("Error saving form:", e)
    #     else:
    #         print("Form is not valid:", form.errors)
    # else:
    #     form = Attendanceform()
    
    # faculty = courseselected.objects.get(user = faculty)    
    # Courses = courseselected.objects.filter(Branch = faculty.Branch, Semester = faculty.Semester,Subject = faculty.Courses)
    # profile_picture = user.images.url if user.images else None
    # current_user = user.f_fname
    # context = {
    #     'current_user': current_user,
    #     'profile_picture': profile_picture,
    #     'details': [user],
    #     'form':form,
    #     'Courses':Courses
       
       
    # }
    # return render(request,"attendancebyfaculty.html",context)
def attendance_faculty(request):
    if 'f_username' not in request.session:
        return redirect('faclogin')

    username = request.session.get('f_username')

    try:
        user = faculty_login.objects.get(f_username=username)
    except faculty_login.DoesNotExist:
        return redirect('faclogin')

    if request.method == "POST":
        form = Attendanceform(request.POST)
        if form.is_valid():
            try:
                instance = form.save(commit=False)
                instance.faculty = user  # Only if Attendance model has a ForeignKey to faculty_login
                instance.save()
                print("Attendance marked")
                return redirect('/admin/')  # Or any success page
            except Exception as e:
                print("Error saving form:", e)
        else:
            print("Form is not valid:", form.errors)
    else:
        form = Attendanceform()

    # Fetch course details based on faculty's username
   
    # Change from .get() to .filter() to handle multiple courses
    faculty_data = courseselected.objects.filter(faculty=user)  # This returns a queryset
    Courses = courseselected.objects.filter(
        Branch__in=[course.Branch for course in faculty_data],  # Filter courses by Branch and Semester
        Semester__in=[course.Semester for course in faculty_data],
        Courses__in=[course.Courses for course in faculty_data]
    )
    
    # You need to adjust how you fetch studentdetails to account for multiple courses
    # If you want to fetch students based on the same semester, use filter
    studentdetails = studentsubjects.objects.filter(Semester__in=[course.Semester for course in faculty_data])
    
    profile_picture = user.images.url if user.images else None
    current_user = user.f_fname

    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details': [user],
        'form': form,
        'Courses': Courses,
        'studentdetails': studentdetails
    }

    return render(request, "attendancebyfaculty.html", context)


def _get_logged_faculty(request):
    username = request.session.get('f_username')
    if not username:
        return None
    try:
        return faculty_login.objects.get(f_username=username)
    except faculty_login.DoesNotExist:
        return None


def _apply_faculty_correction(item):
    fac = item.faculty
    if item.proposed_title and item.proposed_title != 'Select':
        fac.title = item.proposed_title
    if item.proposed_qualification and item.proposed_qualification != 'Select':
        fac.qualification = item.proposed_qualification
    if (item.proposed_experience or '').strip():
        fac.experience = item.proposed_experience.strip()
    if (item.proposed_phone or '').strip():
        fac.f_phone = item.proposed_phone.strip()
    if item.proposed_photo:
        fac.images = item.proposed_photo
    fac.save()


def faculty_profile_correction(request):
    user = _get_logged_faculty(request)
    if not user:
        return redirect('faclogin')

    if request.method == 'POST':
        form = FacultyProfileCorrectionForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.faculty = user
            item.status = 'pending_hod'
            item.save()
            messages.success(request, 'Correction submitted. Waiting for HoD approval.')
            return redirect('faculty_profile_correction')
        messages.error(request, form.non_field_errors().as_text() or 'Please check the form.')
    else:
        form = FacultyProfileCorrectionForm(initial={
            'proposed_title': user.title,
            'proposed_qualification': user.qualification,
            'proposed_experience': user.experience,
            'proposed_phone': user.f_phone,
        })

    return render(request, 'faculty_profile_correction.html', {
        'form': form,
        'my_requests': FacultyProfileCorrection.objects.filter(faculty=user),
        'current_user': user.f_fname,
        'profile_picture': user.images.url if user.images else None,
        'faculty': user,
    })


def faculty_correction_approvals(request):
    user = _get_logged_faculty(request)
    if not user:
        return redirect('faclogin')

    from djangoapp import roles as _roles
    special = _roles.approver_role(user)
    can_approve = special in ('HoD', 'Principal')
    stage = 'pending_hod' if special == 'HoD' else ('pending_principal' if special == 'Principal' else '')
    pending = FacultyProfileCorrection.objects.none()
    if special == 'HoD':
        pending = FacultyProfileCorrection.objects.filter(status='pending_hod', faculty__f_branch=user.f_branch)
    elif special == 'Principal':
        pending = FacultyProfileCorrection.objects.filter(status='pending_principal')

    if request.method == 'POST' and can_approve:
        pk = request.POST.get('request_id')
        decision = request.POST.get('decision')
        note = (request.POST.get('note') or '').strip()
        item = FacultyProfileCorrection.objects.filter(pk=pk).first()
        if item:
            if special == 'HoD' and item.status == 'pending_hod':
                item.hod_note = note
                item.status = 'pending_principal' if decision == 'approve' else 'rejected'
                item.save()
                messages.success(request, 'Request updated.')
            elif special == 'Principal' and item.status == 'pending_principal':
                item.principal_note = note
                item.status = 'pending_admin' if decision == 'approve' else 'rejected'
                item.save()
                messages.success(request, 'Request updated.')
        return redirect('faculty_correction_approvals')

    return render(request, 'faculty_correction_approvals.html', {
        'pending': pending,
        'can_approve': can_approve,
        'approver_role': special,
        'stage': stage,
        'current_user': user.f_fname,
        'profile_picture': user.images.url if user.images else None,
    })


def faculty_registration_approvals(request):
    """HoD / Principal review of new faculty registrations."""
    user = _get_logged_faculty(request)
    if not user:
        return redirect('faclogin')

    from djangoapp import roles as _roles
    special = _roles.approver_role(user)
    can_approve = special in ('HoD', 'Principal')
    stage = 'pending_hod' if special == 'HoD' else ('pending_principal' if special == 'Principal' else '')

    pending = []
    if special == 'HoD':
        pending = faculty_login.objects.filter(
            approval_status='pending_hod', f_branch=user.f_branch,
        ).exclude(pk=user.pk)
    elif special == 'Principal':
        pending = faculty_login.objects.filter(
            approval_status='pending_principal',
        ).exclude(pk=user.pk)

    if request.method == 'POST' and can_approve:
        target = faculty_login.objects.filter(pk=request.POST.get('request_id')).first()
        decision = request.POST.get('decision')
        note = (request.POST.get('note') or '').strip()
        if target and target.pk != user.pk and target.approval_status == stage:
            by = f'{user.f_fname} {user.f_lname}'.strip()
            if special == 'HoD' and target.f_branch == user.f_branch:
                _record_step(target, 'hod', 'approved' if decision == 'approve' else 'rejected', note, by)
                target.approval_status = (
                    _registration_stage_after(target, 'hod') if decision == 'approve' else 'rejected'
                )
                _mark_skipped_steps(target)
                target.save()
                messages.success(request, 'Registration updated.')
            elif special == 'Principal':
                _record_step(target, 'principal', 'approved' if decision == 'approve' else 'rejected', note, by)
                target.approval_status = 'pending_admin' if decision == 'approve' else 'rejected'
                target.save()
                messages.success(request, 'Registration updated.')
        return redirect('faculty_registration_approvals')

    history_qs = faculty_login.objects.exclude(registered_at=None).exclude(pk=user.pk)
    if special == 'HoD':
        history_qs = history_qs.filter(f_branch=user.f_branch)
    elif special != 'Principal':
        history_qs = history_qs.none()
    history = sorted(history_qs, key=lambda f: f.registered_at, reverse=True)

    return render(request, 'faculty_registration_approvals.html', {
        'history': history,
        'pending': pending,
        'can_approve': can_approve,
        'approver_role': special,
        'stage': stage,
        'current_user': user.f_fname,
        'profile_picture': user.images.url if user.images else None,
    })


def _admin_required(request):
    return request.session.get('is_college_admin') is True


DESK_CHOICES = [('principal', "Principal's Desk")] + [
    (d['code'], f"HoD's Desk · {d['name']}") for d in DEPARTMENTS
]
_HOD_PAGES = {'CSE': 'csehod', 'CE': 'cehod', 'EC': 'ecehod', 'EEE': 'eeehod'}


def _desk_public_url(key):
    from django.urls import reverse
    if key == 'principal':
        return reverse('principaldesk')
    if key in _HOD_PAGES:
        return reverse(_HOD_PAGES[key])
    return department_url(DEPT_BY_CODE[key]) + 'hod/'


def admin_desks(request):
    """Publish the Principal's Desk and each department's HoD's Desk."""
    if not _admin_required(request):
        return redirect('admin_login')

    valid = dict(DESK_CHOICES)
    selected = request.GET.get('desk', 'principal')
    if selected not in valid:
        selected = 'principal'

    if request.method == 'POST':
        desk_key = request.POST.get('desk', selected)
        if desk_key not in valid:
            return redirect('admin_desks')
        action = request.POST.get('action', 'save')
        entry = DeskMessage.objects.filter(desk=desk_key).first()

        if action == 'delete':
            if entry:
                entry.delete()
                messages.success(request, f'{valid[desk_key]} removed. The default text will show.')
            return redirect(f'/admin/desks/?desk={desk_key}')

        source = faculty_login.objects.filter(pk=(request.POST.get('faculty_id') or '').strip()).first() \
            if request.POST.get('faculty_id') else None
        name = (request.POST.get('name') or '').strip()
        designation = (request.POST.get('designation') or '').strip()
        text = (request.POST.get('message') or '').strip()
        if source and not name:
            title = (getattr(source, 'title', '') or '').strip()
            name = f'{title} {source.f_fname} {source.f_lname}'.strip() if title and title != 'Select' \
                else f'{source.f_fname} {source.f_lname}'.strip()

        if not name or not text:
            messages.error(request, 'Name and message are required.')
            return redirect(f'/admin/desks/?desk={desk_key}')

        if entry is None:
            entry = DeskMessage(desk=desk_key)
        entry.name = name
        entry.designation = designation
        entry.message = text
        entry.is_published = request.POST.get('is_published') == 'on'
        uploaded = request.FILES.get('photo')
        if uploaded:
            entry.photo = uploaded
        elif source and source.images and not entry.photo:
            try:
                from django.core.files.base import ContentFile
                source.images.open('rb')
                entry.photo.save(source.images.name.split('/')[-1],
                                 ContentFile(source.images.read()), save=False)
            except Exception:
                pass
        entry.save()
        state = 'published' if entry.is_published else 'saved as draft (not visible to visitors)'
        messages.success(request, f'{valid[desk_key]} {state}.')
        return redirect(f'/admin/desks/?desk={desk_key}')

    # Who can be picked to fill the form: the Principal, or HoDs/staff of that department.
    accounts = faculty_login.objects.filter(approval_status='approved')
    if selected == 'principal':
        candidates = [a for a in accounts if a.has_role('Principal')]
    else:
        code = DEPT_BRANCH_CODES.get(selected)
        candidates = accounts.filter(f_branch=code) if code else accounts.none()
    candidates = sorted(candidates, key=lambda a: (not (a.has_role('HoD') or a.has_role('Principal')),
                                                   a.f_fname.lower()))

    return render(request, 'admin_desks.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'desks': [(key, label, DeskMessage.objects.filter(desk=key).first()) for key, label in DESK_CHOICES],
        'selected': selected,
        'selected_label': valid[selected],
        'entry': DeskMessage.objects.filter(desk=selected).first(),
        'candidates': candidates,
        'public_url': _desk_public_url(selected),
    })


def admin_registrations(request):
    """Final admin approval for new faculty registrations."""
    if not _admin_required(request):
        return redirect('admin_login')

    if request.method == 'POST':
        target = faculty_login.objects.filter(
            pk=request.POST.get('request_id'), approval_status='pending_admin',
        ).first()
        note = (request.POST.get('note') or '').strip()
        if target:
            _record_step(target, 'admin',
                         'approved' if request.POST.get('decision') == 'approve' else 'rejected',
                         note, request.session.get('admin_username', 'Admin'))
            if request.POST.get('decision') == 'approve':
                from django.db import IntegrityError
                from djangoapp.faculty_ids import next_faculty_id
                target.approval_status = 'approved'
                issued = False
                for _ in range(5):
                    # Final approval: this is the moment the Faculty ID is issued.
                    target.Faculty_id = next_faculty_id(target.f_branch)
                    try:
                        target.save()
                        issued = True
                        break
                    except IntegrityError:
                        continue
                if issued:
                    messages.success(
                        request,
                        f'{target.f_fname} {target.f_lname} approved. Faculty ID issued: '
                        f'{target.Faculty_id}. They can now sign in.')
                else:
                    messages.error(request, 'Could not issue a Faculty ID. Please try again.')
                return redirect('admin_registrations')
            target.approval_status = 'rejected'
            messages.success(request, 'Registration rejected.')
            target.save()
        return redirect('admin_registrations')

    return render(request, 'admin_registrations.html', {
        'pending': faculty_login.objects.filter(approval_status='pending_admin'),
        'in_progress': faculty_login.objects.filter(
            approval_status__in=['pending_hod', 'pending_principal']),
        'rejected': faculty_login.objects.filter(approval_status='rejected'),
        'history': sorted(faculty_login.objects.exclude(registered_at=None),
                          key=lambda f: f.registered_at, reverse=True),
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def admin_login_form(request):
    """College admin username / password form (reached from the /admin/ chooser)."""
    if _admin_required(request):
        return redirect('admin_dashboard')
    from djangoapp.portal_views import key_gate, KEY_FLAG
    gate = key_gate(request)
    if gate:
        return gate
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if (
            username == getattr(settings, 'COLLEGE_ADMIN_USERNAME', 'admin')
            and password == getattr(settings, 'COLLEGE_ADMIN_PASSWORD', 'admin123')
        ):
            request.session['is_college_admin'] = True
            request.session['admin_username'] = username
            request.session.pop(KEY_FLAG, None)
            return redirect('admin_dashboard')
        messages.error(request, 'Invalid admin username or password.')
    return render(request, 'admin_login.html')


def admin_logout_college(request):
    for key in (
        'is_college_admin',
        'admin_username',
        'is_superadmin',
        'superadmin_secret_ok',
        'superadmin_username',
        'new_super_secret',
    ):
        request.session.pop(key, None)
    return redirect('admin_login')


def admin_dashboard(request):
    if not _admin_required(request):
        return redirect('admin_login')
    context = {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'student_count': student_login.objects.count(),
        'faculty_count': faculty_login.objects.count(),
        'notice_count': Notice.objects.count(),
        'gallery_count': gallery.objects.count(),
        'course_count': course.objects.count(),
        'recent_students': student_login.objects.all()[:5],
        'recent_faculty': faculty_login.objects.all()[:5],
    }
    return render(request, 'admin_dashboard.html', context)


def admin_students(request):
    if not _admin_required(request):
        return redirect('admin_login')
    return render(request, 'admin_students.html', {
        'students': student_login.objects.all(),
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def admin_faculty(request):
    if not _admin_required(request):
        return redirect('admin_login')
    return render(request, 'admin_faculty.html', {
        'faculty_list': faculty_login.objects.all(),
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def _ensure_programmes():
    from djangoapp.programmes_seed import seed_programmes
    if not Programme.objects.exists():
        seed_programmes()


def departments_list(request):
    """All departments with their UG / PG programmes."""
    _ensure_programmes()
    by_dept = {}
    for p in Programme.objects.all():
        for code in p.dept_codes:
            by_dept.setdefault(code, []).append(p)
    cards = []
    for d in DEPARTMENTS:
        items = by_dept.get(d['code'], [])
        cards.append({
            'dept': d, 'url': department_url(d),
            'ug': [p for p in items if p.level == 'UG'],
            'pg': [p for p in items if p.level == 'PG'],
            'phd': [p for p in items if p.level == 'PHD'],
        })
    return render(request, 'departments.html', {'cards': cards})


DEPT_SECTIONS = ('overview', 'programmes', 'vision', 'hod', 'faculty', 'facilities', 'placement', 'events')


def department_detail(request, slug, section='overview'):
    """The one public page used by every department; one section per page."""
    from django.http import Http404
    dept = DEPT_BY_SLUG.get(slug)
    if dept is None or section not in DEPT_SECTIONS:
        raise Http404('Unknown department page')
    ctx = {'dept': dept, 'section': section, 'content': content_for(dept)}
    if section == 'hod':
        ctx['desk'] = _published_desk(dept['code'])
    elif section == 'faculty':
        _, model = DEPT_FACULTY_MODELS[dept['code']]
        ctx['staff'] = _dept_staff_with_leaders(model, dept['code'])
    elif section == 'programmes':
        _ensure_programmes()
    elif section == 'events':
        from djangoapp.models import DeptActivity
        ctx['activities'] = DeptActivity.objects.filter(dept_code=dept['code'])
    elif section == 'placement':
        from djangoapp.models import PlacementActivity
        ctx['placements'] = PlacementActivity.objects.filter(dept_code=dept['code'])
    return render(request, 'department_detail.html', ctx)


def university_page(request, section='about'):
    """UITCK (the affiliating university) pages; one section per page."""
    from django.http import Http404
    from djangoapp import university_content as uc
    if section not in [slug for slug, _, _ in uc.SECTIONS]:
        raise Http404('Unknown university page')
    ctx = {
        'section': section, 'sections': uc.SECTIONS,
        'university': uc.UNIVERSITY_NAME, 'short': uc.UNIVERSITY_SHORT, 'college': uc.COLLEGE_NAME,
        'about': uc.ABOUT, 'about_cards': uc.ABOUT_CARDS, 'curriculum': uc.CURRICULUM,
        'academics': uc.ACADEMICS, 'placement': uc.PLACEMENT, 'placement_points': uc.PLACEMENT_POINTS,
        'achievement_areas': uc.ACHIEVEMENT_AREAS, 'achievements_note': uc.ACHIEVEMENTS_NOTE,
        'cultural': uc.CULTURAL, 'cultural_events': uc.CULTURAL_EVENTS,
    }
    if section == 'courses':
        _ensure_programmes()
        by_main = {}
        for item in Programme.objects.all():
            by_main.setdefault(item.dept_code, []).append(item)
        ug, pg, phd = [], [], []
        used = set()
        for dept in DEPARTMENTS:
            for item in by_main.get(dept['code'], []):
                depts = [DEPT_BY_CODE[c] for c in item.dept_codes if c in DEPT_BY_CODE]
                used.update(d['code'] for d in depts)
                row = {'p': item, 'depts': [{'dept': d, 'url': department_url(d), 'short': d.get('short', d['code'])} for d in depts]}
                {'UG': ug, 'PG': pg, 'PHD': phd}.get(item.level, ug).append(row)
        ctx.update({
            'ug_courses': ug, 'pg_courses': pg, 'phd_courses': phd,
            'course_total': len(ug) + len(pg) + len(phd),
            'course_depts': len(used),
        })
    elif section == 'syllabus':
        _ensure_programmes()
        all_items = list(Programme.objects.all())
        rows = []
        for d in DEPARTMENTS:
            mine = [p for p in all_items if d['code'] in p.dept_codes]
            rows.append({
                'dept': d, 'url': department_url(d),
                'ug': [p for p in mine if p.level == 'UG'],
                'pg': [p for p in mine if p.level == 'PG'],
                'phd': [p for p in mine if p.level == 'PHD'],
            })
        ctx['syllabus_rows'] = rows
    return render(request, 'university.html', ctx)


def admin_university(request):
    """Admin 'University' bar: upload / replace / remove the syllabus PDF of every programme."""
    if not _admin_required(request):
        return redirect('admin_login')
    from djangoapp import university_content as uc
    _ensure_programmes()

    if request.method == 'POST':
        item = Programme.objects.filter(pk=request.POST.get('programme_id')).first()
        action = request.POST.get('action')
        if item is None:
            messages.error(request, 'Programme not found.')
        elif action == 'remove':
            item.syllabus = None
            item.save()
            messages.success(request, f'Syllabus removed for {item.name}.')
        elif action == 'upload':
            upload = request.FILES.get('syllabus')
            if not upload:
                messages.error(request, 'Choose a PDF file first.')
            elif not upload.name.lower().endswith('.pdf'):
                messages.error(request, 'Only PDF files can be uploaded as a syllabus.')
            elif upload.size > 25 * 1024 * 1024:
                messages.error(request, 'The PDF is larger than 25 MB.')
            else:
                item.syllabus = upload
                item.save()
                messages.success(request, f'Syllabus saved for {item.name}.')
        tab = request.POST.get('tab')
        return redirect(f'/admin/university/?tab={tab}' if tab in ('UG', 'PG', 'PHD') else 'admin_university')

    level_rank = {'UG': 0, 'PG': 1, 'PHD': 2}
    dept_rank = {d['code']: i for i, d in enumerate(DEPARTMENTS)}
    items = sorted(Programme.objects.all(), key=lambda p: (level_rank.get(p.level, 9), dept_rank.get(p.dept_code, 99), p.order))
    rows = [{'p': p, 'depts': ' / '.join(DEPT_BY_CODE[c].get('short', c) if len(p.dept_codes) > 1 else DEPT_BY_CODE[c]['name']
                                          for c in p.dept_codes if c in DEPT_BY_CODE)} for p in items]
    groups = []
    for code, label, icon in (('UG', 'Undergraduate (B.Tech)', 'bi-mortarboard'),
                              ('PG', 'Postgraduate (M.Tech)', 'bi-journal-bookmark'),
                              ('PHD', 'Doctoral (Ph.D.)', 'bi-award')):
        g_rows = [r for r in rows if r['p'].level == code]
        groups.append({'code': code, 'label': label, 'icon': icon, 'rows': g_rows, 'total': len(g_rows),
                       'uploaded': sum(1 for r in g_rows if r['p'].syllabus)})
    tab = request.GET.get('tab', 'UG').upper()
    if tab not in ('UG', 'PG', 'PHD'):
        tab = 'UG'
    uploaded = sum(1 for p in items if p.syllabus)
    return render(request, 'admin_university.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'university': uc.UNIVERSITY_NAME, 'short': uc.UNIVERSITY_SHORT, 'sections': uc.SECTIONS,
        'groups': groups, 'tab': tab,
        'total': len(items), 'uploaded': uploaded, 'pending': len(items) - uploaded,
    })


def admin_programmes(request):
    """Add / edit UG and PG programmes (and PG subjects) for every department."""
    if not _admin_required(request):
        return redirect('admin_login')
    _ensure_programmes()

    selected = request.GET.get('dept', 'CSE').upper()
    if selected not in DEPT_BY_CODE:
        selected = 'CSE'

    if request.method == 'POST':
        dept = (request.POST.get('dept') or selected).upper()
        if dept not in DEPT_BY_CODE:
            return redirect('admin_programmes')
        action = request.POST.get('action', 'add')
        if action == 'delete':
            Programme.objects.filter(pk=request.POST.get('programme_id')).delete()
            messages.success(request, 'Programme removed.')
            return redirect(f'/admin/programmes/?dept={dept}')

        name = (request.POST.get('name') or '').strip()
        level = request.POST.get('level') if request.POST.get('level') in ('UG', 'PG', 'PHD') else 'UG'
        if not name:
            messages.error(request, 'Programme name is required.')
            return redirect(f'/admin/programmes/?dept={dept}')
        try:
            order = int(request.POST.get('order') or 0)
        except ValueError:
            order = 0
        values = {
            'level': level, 'name': name, 'order': order,
            'duration': (request.POST.get('duration') or '').strip(),
            'intake': (request.POST.get('intake') or '').strip(),
            'description': (request.POST.get('description') or '').strip(),
            'subjects': (request.POST.get('subjects') or '').strip(),
        }
        def _shared(main):
            codes = [c for c in request.POST.getlist('shared') if c in DEPT_BY_CODE and c != main]
            return ','.join(dict.fromkeys(codes))

        upload = request.FILES.get('syllabus')

        if action == 'update':
            item = Programme.objects.filter(pk=request.POST.get('programme_id')).first()
            if item:
                values['shared_depts'] = _shared(item.dept_code)
                for key, value in values.items():
                    setattr(item, key, value)
                if upload:
                    item.syllabus = upload
                elif request.POST.get('remove_syllabus'):
                    item.syllabus = None
                item.save()
                messages.success(request, f'Updated {item.name}.')
        else:
            Programme.objects.create(dept_code=dept, shared_depts=_shared(dept), syllabus=upload, **values)
            messages.success(request, f'Added {level} programme: {name}.')
        return redirect(f'/admin/programmes/?dept={dept}')

    items = Programme.for_dept(selected)
    return render(request, 'admin_programmes.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'departments': DEPARTMENTS,
        'selected': selected,
        'selected_name': DEPT_BY_CODE[selected]['name'],
        'ug': [p for p in items if p.level == 'UG'],
        'pg': [p for p in items if p.level == 'PG'],
        'phd': [p for p in items if p.level == 'PHD'],
        'public_url': department_url(DEPT_BY_CODE[selected]),
    })


def _faculty_page_url(code):
    """Public URL where a department's faculty list appears."""
    return department_url(DEPT_BY_CODE[code]) + 'faculty/'


def admin_dept_faculty(request):
    """Add/list faculty profiles shown on department public pages.

    The college admin can edit any department (/admin/dept-faculty/); a department login
    can edit only its own department (/portal/department/faculty/).
    """
    from djangoapp.portal_views import current_portal
    portal = request.path.startswith('/portal/')
    if portal:
        acc = current_portal(request, 'dept')
        if not acc:
            return redirect('admin_login')
        locked = acc.dept_code if acc.dept_code in DEPT_FACULTY_MODELS else None
        if not locked:
            return redirect('dept_portal')
        back_url = lambda d: '/portal/department/faculty/'
        fail_url = '/portal/department/faculty/'
    else:
        if not _admin_required(request):
            return redirect('admin_login')
        locked = None
        back_url = lambda d: f'/admin/dept-faculty/?dept={d}'
        fail_url = '/admin/dept-faculty/'

    selected = locked or request.GET.get('dept', 'CSE').upper()
    if selected not in DEPT_FACULTY_MODELS:
        selected = 'CSE'

    if request.method == 'POST':
        action = request.POST.get('action', 'add')
        dept = locked or (request.POST.get('dept') or selected).upper()
        if dept not in DEPT_FACULTY_MODELS:
            messages.error(request, 'Invalid department.')
            return redirect(fail_url)

        model = DEPT_FACULTY_MODELS[dept][1]

        if action == 'delete':
            pk = request.POST.get('staff_id')
            model.objects.filter(pk=pk).delete()
            messages.success(request, 'Department faculty removed.')
            return redirect(back_url(dept))

        from djangoapp import education as edu
        detail_keys = ('subjects_taught', 'journals')

        if action == 'update':
            # Edit the profile details / photo of an existing staff entry.
            entry = model.objects.filter(pk=request.POST.get('staff_id')).first()
            if entry:
                for key in detail_keys:
                    setattr(entry, key, (request.POST.get(key) or '').strip())
                entry.education = edu.dump(request.POST.get)
                for key in ('Position', 'Qualification'):
                    value = (request.POST.get(key) or '').strip()
                    if value or key == 'Qualification':
                        setattr(entry, key, value)
                from djangoapp.faculty_ids import format_join_date
                posted_date = (request.POST.get('join_date') or '').strip()
                entry.join_date = format_join_date(posted_date) or ''
                if request.FILES.get('images'):
                    entry.images = request.FILES['images']
                entry.save()
                messages.success(request, f'Updated {entry.Name}.')
            return redirect(back_url(dept))

        faculty_pk = (request.POST.get('faculty_id') or '').strip()
        name = (request.POST.get('Name') or '').strip()
        position = (request.POST.get('Position') or '').strip()
        qualification = (request.POST.get('Qualification') or '').strip()
        photo = request.FILES.get('images')

        source = None
        if faculty_pk:
            source = faculty_login.objects.filter(pk=faculty_pk).first()
            if source:
                title = (getattr(source, 'title', '') or '').strip()
                if title and title != 'Select':
                    name = f'{title} {source.f_fname} {source.f_lname}'.strip()
                else:
                    name = f'{source.f_fname} {source.f_lname}'.strip()
                if not position:
                    position = source.role if source.role != 'Select' else ''
                if not qualification:
                    qualification = (
                        source.qualification
                        if getattr(source, 'qualification', 'Select') != 'Select'
                        else ''
                    )
                if not photo and source.images:
                    photo = source.images

        if not name or not position:
            messages.error(request, 'Select a faculty name and ensure position is filled.')
        else:
            entry = model(
                Name=name,
                Position=position,
                Qualification=qualification or '',
            )
            for key in detail_keys:
                typed = (request.POST.get(key) or '').strip()
                # Typed text wins; otherwise copy from the faculty's own account.
                setattr(entry, key, typed or (getattr(source, key, '') if source else ''))
            entry.education = edu.dump(request.POST.get) or (source.education if source else '')
            from djangoapp.faculty_ids import format_join_date
            entry.join_date = (
                format_join_date(request.POST.get('join_date'))
                or (format_join_date(source.join_date) if source else None)
                or ''
            )
            uploaded = request.FILES.get('images')
            if uploaded:
                entry.images = uploaded
            elif source and source.images:
                try:
                    from django.core.files.base import ContentFile
                    source.images.open('rb')
                    entry.images.save(
                        source.images.name.split('/')[-1],
                        ContentFile(source.images.read()),
                        save=False,
                    )
                except Exception:
                    pass
            entry.save()
            messages.success(
                request,
                f'Added to {DEPT_FACULTY_MODELS[dept][0]} faculty page.',
            )
        return redirect(back_url(dept))

    label, model = DEPT_FACULTY_MODELS[selected]
    branch_map = {code: b for code, b in DEPT_BRANCH_CODES.items() if b}
    portal_faculty = faculty_login.objects.filter(
        approval_status='approved').order_by('f_fname', 'f_lname')
    # Only faculty whose account belongs to this department (the Principal included,
    # in her own department only).
    if selected in branch_map:
        portal_faculty = portal_faculty.filter(f_branch=branch_map[selected])
    else:
        # Departments without a branch of their own (e.g. Applied Science)
        portal_faculty = portal_faculty.none()

    return render(request, 'admin_dept_faculty.html', {
        'portal_mode': portal, 'portal_role': 'dept' if portal else '',
        'portal_title': label, 'portal_user': request.session.get('portal_user', ''),
        'admin_username': request.session.get('admin_username', 'Admin'),
        'departments': DEPT_FACULTY_MODELS,
        'selected_dept': selected,
        'selected_label': label,
        'public_url': _faculty_page_url(selected),
        'staff_list': sorted(model.objects.all(), key=staff_sort_key),
        'blank_education_rows': education_helpers.form_rows(''),
        'portal_faculty': portal_faculty,
    })


def admin_notices(request):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        apply_link = request.POST.get('apply_link', '').strip() or None
        pdf = request.FILES.get('pdf_file')
        is_employment = request.POST.get('is_employment') == 'on'
        if title:
            Notice.objects.create(
                title=title,
                apply_link=apply_link,
                pdf_file=pdf,
                is_employment=is_employment,
            )
            messages.success(
                request,
                'Employment opening published.' if is_employment else 'Notice published.',
            )
            return redirect('admin_notices')
        messages.error(request, 'Title is required.')
    return render(request, 'admin_notices.html', {
        'notices': Notice.objects.all(),
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def admin_delete_student(request, pk):
    if not _admin_required(request):
        return redirect('admin_login')
    student_login.objects.filter(pk=pk).delete()
    messages.success(request, 'Student removed.')
    return redirect('admin_students')


def admin_delete_faculty(request, pk):
    if not _admin_required(request):
        return redirect('admin_login')
    faculty_login.objects.filter(pk=pk).delete()
    messages.success(request, 'Faculty removed.')
    return redirect('admin_faculty')


def admin_edit_faculty(request, pk):
    if not _admin_required(request):
        return redirect('admin_login')
    faculty = get_object_or_404(faculty_login, pk=pk)
    if request.method == 'POST':
        form = FacultyForm(request.POST, request.FILES, instance=faculty)
        if form.is_valid():
            saved = form.save()
            from djangoapp import batches as _batches
            replaced = _batches.make_single_tutor(saved)
            note = f' {", ".join(replaced)} no longer tutor{"s" if len(replaced) == 1 else ""} this batch.' if replaced else ''
            replaced = _batches.make_single_dean(saved)
            if replaced:
                note += f' {", ".join(replaced)} no longer hold{"s" if len(replaced) == 1 else ""} the Dean ({_batches.dean_label(saved.dean_category)}) role.'
            messages.success(request, 'Faculty profile updated.' + note)
            return redirect('admin_faculty')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = FacultyForm(instance=faculty)
    return render(request, 'admin_edit_faculty.html', {
        'form': form,
        'faculty': faculty,
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def admin_delete_notice(request, pk):
    if not _admin_required(request):
        return redirect('admin_login')
    Notice.objects.filter(pk=pk).delete()
    messages.success(request, 'Notice removed.')
    return redirect('admin_notices')


def _get_superadmin_config():
    return SuperAdminConfig.get_solo()


def _generate_secret_key(length=20):
    alphabet = string.ascii_uppercase + string.digits
    return 'GEC-' + ''.join(secrets.choice(alphabet) for _ in range(length))


def superadmin_secret(request):
    """Step 1: ask for secret key before showing superadmin login."""
    if not _admin_required(request):
        return redirect('admin_login')
    if request.session.get('is_superadmin'):
        return redirect('superadmin_dashboard')
    if request.method == 'POST':
        secret = request.POST.get('secret_key', '').strip()
        config = _get_superadmin_config()
        if secret == config.secret_key:
            request.session['superadmin_secret_ok'] = True
            return redirect('superadmin_login')
        messages.error(request, 'Invalid secret key.')
    return render(request, 'superadmin_secret.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def superadmin_login(request):
    """Step 2: login credentials after secret key is verified."""
    if not _admin_required(request):
        return redirect('admin_login')
    if not request.session.get('superadmin_secret_ok'):
        return redirect('superadmin_secret')
    if request.session.get('is_superadmin'):
        return redirect('superadmin_dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        config = _get_superadmin_config()
        if username == config.username and password == config.password:
            request.session['is_superadmin'] = True
            request.session['superadmin_username'] = username
            return redirect('superadmin_dashboard')
        messages.error(request, 'Invalid superadmin username or password.')
    return render(request, 'superadmin_login.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
    })


def superadmin_dashboard(request):
    if not _admin_required(request):
        return redirect('admin_login')
    if not request.session.get('is_superadmin'):
        if request.session.get('superadmin_secret_ok'):
            return redirect('superadmin_login')
        return redirect('superadmin_secret')
    context = {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'superadmin_username': request.session.get('superadmin_username', 'Superadmin'),
        'student_count': student_login.objects.count(),
        'faculty_count': faculty_login.objects.count(),
        'notice_count': Notice.objects.count(),
        'gallery_count': gallery.objects.count(),
        'application_count': application_form.objects.count(),
        'students': student_login.objects.all()[:20],
        'faculty_list': faculty_login.objects.all()[:20],
    }
    return render(request, 'superadmin_dashboard.html', context)


def superadmin_logout(request):
    request.session.pop('is_superadmin', None)
    request.session.pop('superadmin_secret_ok', None)
    request.session.pop('superadmin_username', None)
    return redirect('admin_dashboard')


def admin_manage_superadmin(request):
    """Admin page to change superadmin credentials and generate a new secret key."""
    if not _admin_required(request):
        return redirect('admin_login')
    config = _get_superadmin_config()
    new_secret = request.session.pop('new_super_secret', None)
    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'update_credentials':
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '').strip()
            confirm = request.POST.get('confirm_password', '').strip()
            if not username or not password:
                messages.error(request, 'Username and password are required.')
            elif password != confirm:
                messages.error(request, 'Password and confirm password do not match.')
            else:
                config.username = username
                config.password = password
                config.save()
                request.session.pop('is_superadmin', None)
                request.session.pop('superadmin_secret_ok', None)
                request.session.pop('superadmin_username', None)
                messages.success(request, 'Superadmin credentials updated. They must log in again.')
            return redirect('admin_manage_superadmin')
        if action == 'generate_secret':
            generated = _generate_secret_key()
            config.secret_key = generated
            config.save()
            request.session.pop('is_superadmin', None)
            request.session.pop('superadmin_secret_ok', None)
            request.session.pop('superadmin_username', None)
            request.session['new_super_secret'] = generated
            messages.success(request, 'New secret key generated. Copy it now — it will not be shown again.')
            return redirect('admin_manage_superadmin')
    masked = (
        config.secret_key[:4] + '••••••••' + config.secret_key[-4:]
        if len(config.secret_key) > 8 else '••••••••'
    )
    return render(request, 'admin_manage_superadmin.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'config': config,
        'new_secret': new_secret,
        'masked_secret': masked,
    })


def admin_profile_corrections(request):
    if not _admin_required(request):
        return redirect('admin_login')

    pending = FacultyProfileCorrection.objects.filter(status='pending_admin')
    if request.method == 'POST':
        pk = request.POST.get('request_id')
        decision = request.POST.get('decision')
        note = (request.POST.get('note') or '').strip()
        item = FacultyProfileCorrection.objects.filter(pk=pk, status='pending_admin').first()
        if item:
            item.admin_note = note
            if decision == 'approve':
                _apply_faculty_correction(item)
                item.status = 'approved'
                messages.success(request, 'Correction approved and applied.')
            else:
                item.status = 'rejected'
                messages.success(request, 'Correction rejected.')
            item.save()
        return redirect('admin_profile_corrections')

    return render(request, 'admin_profile_corrections.html', {
        'pending': pending,
        'admin_username': request.session.get('admin_username', 'Admin'),
    })

