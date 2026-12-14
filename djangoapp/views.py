import secrets
import string
from copy import error
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template import loader
from djangoapp.models import (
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

DEPT_FACULTY_MODELS = {
    'CSE': ('Computer Science & Engineering', csefacaulty),
    'CE': ('Civil Engineering', cefacaulty),
    'EC': ('Electronics & Communication', ecefaculty),
    'EEE': ('Electrical & Electronics', eeefaculty),
    'ME': ('Mechanical Engineering', mefaculty),
    'AS': ('Applied Science', asfaculty),
}
from djangoapp.forms import (
    Attendanceform,
    EmployForm,
    FacultyForm,
    FacultyProfileCorrectionForm,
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
def Faculty(request):
    if request.session.get('f_username'):
        return redirect('facultydashboard')
    if request.method =="POST":
        form = FacultyForm(request.POST,request.FILES)
        if form.is_valid():
            print('valid')
            try:
                faculty =form.save()
                print(vars(faculty))
                print("done")
                messages.success(request, 'Account was created for ')
                return redirect('faclogin')
                
            except:
                pass
    else:
        form=FacultyForm()
    return render(request,'facultylog.html',{'form':form})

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
            username = request.POST.get('username')
            password = request.POST.get('password')
            print(username)
            print(password)
            
            user = faculty_login.objects.filter(f_username=username, f_password=password).first()
            print(user)
            if user:
               request.session['f_username'] = username
               request.session['f_fname'] = user.f_fname
               request.session['f_special'] = getattr(user, 'special_responsibility', 'None') or 'None'
               request.session['f_branch'] = user.f_branch
               return redirect('facultydashboard')
            else:
                messages.error(request,"Invalid Username or Password.....!")
        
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
    return render(request,"principaldesk.html")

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
       context= {
           'current_user':current_user,
           'profile_picture':profile_picture
       }
       return render(request,'facultydashboard.html',context)
    else:
       return redirect('faclogin')
   
def logout_faculty(request):
    for key in ('f_username', 'f_fname', 'f_special', 'f_branch'):
        if key in request.session:
            del request.session[key]
    return redirect('/fac_login')
   
#department
def civilengineering(request):
   return render(request, 'civil.html')

def cse(request):
   return render(request, 'cse.html')

def ece(request):
   return render(request, 'ece.html')

def eee(request):
   return render(request, 'eee.html')

def eeevission(request):
    return render(request, 'eeevission.html')

def eeehod(request):
    return render(request, 'eeehod.html')

def eeefaculty_page(request):
    return render(request, 'eeefaculty.html', {
        'staff': eeefaculty.objects.all(),
    })

def eeefacilities(request):
    return render(request, 'eeefacilities.html')

def eeepublications(request):
    return render(request, 'eeepublications.html')

def eeeplacement(request):
    return render(request, 'eeeplacement.html')

def eeeevents(request):
    return render(request, 'eeeevents.html')

def eeeclubs(request):
    return render(request, 'eeeclubs.html')

def Me_engineering(request):
   return render(request, 'mechanical.html', {
       'staff': mefaculty.objects.all(),
   })

def applied(request):
    return render(request,'appliedscience.html', {
        'staff': asfaculty.objects.all(),
    })

def csehod(request):
    return render(request,'csehod.html')

def csefacilities(request):
    return render(request,'csefacilities.html')

def csepublications(request):
    return render(request,'csepublications.html')
def cseplacement(request):
    return render(request,'cseplacement.html')
def cseclubs(request):
    return render(request,'cseclubs.html')
#department_civil
def cefaculty(request):
    files= cefacaulty.objects.all()
    return render(request,'civilfaculty.html',{'files':files})

def cehod(request):
    return render(request,"cehod.html")
def cevission(request):
    return render(request,"cevissionmission.html")

def ceclubs(request):
    return render(request,"clubs.html")

def cefacilities(request):
    return render(request,"cefacilities.html")

def cepublications(request):
    return render(request,"cepublications.html")

def ceplacement(request):
    return render(request,"ceplacement.html")

def ceevents(request):
    return render(request,"ceevents.html")

#computerscience_department
def csevission(request):
    return render(request,"csevission.html")

def cseevents(request):
    return render(request,"cseevents.html")

def csefaculty(request):
     staff= csefacaulty.objects.all()
     return render(request,'csefaculty.html',{'staff':staff})
 
def ece_faculty(request):
     staff= ecefaculty.objects.all()
     return render(request,'ecefaculty.html',{'staff':staff})

def ecevission(request):
    return render(request,'ecevission.html')

def ecehod(request):
    return render(request,'ecehod.html')

def ecepublications(request):
    return render(request,'ecepublications.html')

def ecefacilities(request):
    return render(request,'ecefacilities.html')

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
        return redirect('stu_login')

    try:
        user = student_login.objects.get(username=username)
    except student_login.DoesNotExist:
        return redirect('stu_login')

    if request.method == "POST":  
        form = applicationform(request.POST)
        if form.is_valid():
            try:
                form.save()
                print("Form saved successfully.")
                return redirect('/applicationform/')
            except Exception as e:
                print(f"Error saving form: {e}")
        else:
            print("Form is not valid:", form.errors)
    else:
        form = applicationform()  
        
    app = application_form.objects.filter(university_no=user.univ_no)
    profile_picture = user.picture.url if user.picture else None
    current_user = user.s_fname
    tutors = faculty_login.objects.filter(role='Tutor')
    hods = faculty_login.objects.filter(role='HOD')
    principals = faculty_login.objects.filter(role='Principal')
    print(tutors)


    context = {
        'current_user': current_user,
        'profile_picture': profile_picture,
        'details': [user],
        'tutors': tutors,
        'hods': hods,
        'principals': principals,
        'form': form,
        'app':app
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

    special = user.special_responsibility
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


def _admin_required(request):
    return request.session.get('is_college_admin') is True


def admin_login(request):
    if _admin_required(request):
        return redirect('admin_dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if (
            username == getattr(settings, 'COLLEGE_ADMIN_USERNAME', 'admin')
            and password == getattr(settings, 'COLLEGE_ADMIN_PASSWORD', 'admin123')
        ):
            request.session['is_college_admin'] = True
            request.session['admin_username'] = username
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


def admin_dept_faculty(request):
    """Add/list faculty profiles shown on department public pages."""
    if not _admin_required(request):
        return redirect('admin_login')

    selected = request.GET.get('dept', 'CSE').upper()
    if selected not in DEPT_FACULTY_MODELS:
        selected = 'CSE'

    if request.method == 'POST':
        action = request.POST.get('action', 'add')
        dept = (request.POST.get('dept') or selected).upper()
        if dept not in DEPT_FACULTY_MODELS:
            messages.error(request, 'Invalid department.')
            return redirect('admin_dept_faculty')

        model = DEPT_FACULTY_MODELS[dept][1]

        if action == 'delete':
            pk = request.POST.get('staff_id')
            model.objects.filter(pk=pk).delete()
            messages.success(request, 'Department faculty removed.')
            return redirect(f'/admin/dept-faculty/?dept={dept}')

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
        return redirect(f'/admin/dept-faculty/?dept={dept}')

    label, model = DEPT_FACULTY_MODELS[selected]
    branch_map = {
        'CSE': 'CSE',
        'CE': 'CE',
        'EC': 'EC',
        'EEE': 'EEE',
        'ME': 'ME',
    }
    portal_faculty = faculty_login.objects.all().order_by('f_fname', 'f_lname')
    # Filter by matching branch when department maps to a branch code
    if selected in branch_map:
        filtered = portal_faculty.filter(f_branch=branch_map[selected])
        # Fall back to all faculty if none registered in that branch yet
        portal_faculty = filtered if filtered.exists() else portal_faculty

    return render(request, 'admin_dept_faculty.html', {
        'admin_username': request.session.get('admin_username', 'Admin'),
        'departments': DEPT_FACULTY_MODELS,
        'selected_dept': selected,
        'selected_label': label,
        'staff_list': model.objects.all(),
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
            form.save()
            messages.success(request, 'Faculty profile updated.')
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
