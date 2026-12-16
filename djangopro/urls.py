"""
URL configuration for djangopro project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from djangoapp import views
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [

    path('django-admin/', admin.site.urls),
    path('admin/', views.admin_login, name='admin_login'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/students/', views.admin_students, name='admin_students'),
    path('admin/faculty/', views.admin_faculty, name='admin_faculty'),
    path('admin/faculty/edit/<str:pk>/', views.admin_edit_faculty, name='admin_edit_faculty'),
    path('admin/dept-faculty/', views.admin_dept_faculty, name='admin_dept_faculty'),
    path('admin/desks/', views.admin_desks, name='admin_desks'),
    path('admin/programmes/', views.admin_programmes, name='admin_programmes'),
    path('admin/university/', views.admin_university, name='admin_university'),
    path('departments/', views.departments_list, name='departments'),
    path('university/', views.university_page, name='university'),
    path('university/<str:section>/', views.university_page, name='university_section'),
    path('department/<slug:slug>/', views.department_detail, name='department_detail'),
    path('department/<slug:slug>/<str:section>/', views.department_detail, name='department_section'),
    path('admin/notices/', views.admin_notices, name='admin_notices'),
    path('admin/corrections/', views.admin_profile_corrections, name='admin_profile_corrections'),
    path('admin/registrations/', views.admin_registrations, name='admin_registrations'),
    path('admin/superadmin/', views.superadmin_secret, name='superadmin_secret'),
    path('admin/superadmin/login/', views.superadmin_login, name='superadmin_login'),
    path('admin/superadmin/dashboard/', views.superadmin_dashboard, name='superadmin_dashboard'),
    path('admin/superadmin/logout/', views.superadmin_logout, name='superadmin_logout'),
    path('admin/manage-superadmin/', views.admin_manage_superadmin, name='admin_manage_superadmin'),
    path('admin/logout/', views.admin_logout_college, name='admin_logout'),
    path('admin/students/delete/<str:pk>/', views.admin_delete_student, name='admin_delete_student'),
    path('admin/faculty/delete/<str:pk>/', views.admin_delete_faculty, name='admin_delete_faculty'),
    path('admin/notices/delete/<str:pk>/', views.admin_delete_notice, name='admin_delete_notice'),
    path('student/',views.student,name='student'),
    path('faculty/',views.Faculty,name='Faculty'),
    path('faculty/secret/', views.faculty_secret, name='faculty_secret'),
    path('faculty/registered/', views.faculty_registered, name='faculty_registered'),
    path('stulogin/',views.studentlogin,name='studentlogin'),
    path('',views.index),
    path('stulogout/',views.logout,name='logout'),
    path('studentdashboard/',views.studentdashboard,name='studentdashboard'),
    path('facultydashboard/',views.facultydashboard,name='facultydashboard'),
    path('facultylogout/',views.logout_faculty,name='logout_faculty'),
    path('fac_login/',views.faclogin,name='faclogin'),
    path('gallery/',views.pics,name='gallery'),
    path('notices/',views.notices,name='notices'),
    path('employ/login/', views.employ_login_view, name='employlogin'),
    path('employ/register/', views.employ_register, name='employregister'),
    path('employ/logout/', views.employ_logout, name='employlogout'),
    path('employ/apply/<str:pk>/', views.employ_apply, name='employapply'),
    path('liveclass/',views.file_list,name='file_list'),
    path('facultyclass/',views.live_class_update,name='liveclassfaculty'),
    path('civilengineering/',views.civilengineering,name='civilengineering'),
    path('computerscience/',views.cse,name='cse'),
    path('electronics/',views.ece,name='ece'),
    path('mechanical/',views.Me_engineering,name='mechanical'),
    path('appliedscience/',views.applied,name='applied'),
    path('Electrical/',views.eee,name='eee'),
    path('eeevission/',views.eeevission,name='eeevission'),
    path('eeehod/',views.eeehod,name='eeehod'),
    path('eeefaculty/',views.eeefaculty_page,name='eeefaculty'),
    path('eeefacilities/',views.eeefacilities,name='eeefacilities'),
    path('eeepublications/',views.eeepublications,name='eeepublications'),
    path('eeeplacement/',views.eeeplacement,name='eeeplacement'),
    path('eeeevents/',views.eeeevents,name='eeeevents'),
    path('eeeclubs/',views.eeeclubs,name='eeeclubs'),
    path('cefaculty/',views.cefaculty,name='cefaculty'),
    path('cehod/',views.cehod,name="cehod"),
    path('cevisionmission/',views.cevission,name="cevission"),
    path('clubs/',views.ceclubs,name="ceclubs"),
   path('cefacilities/',views.cefacilities,name="cefacilities"),
   path("publications/",views.cepublications,name="cepublications"),
   path("placement/",views.ceplacement,name="ceplacement"),
   path("Events/",views.ceevents,name="ceevents"),
   path("campus/",views.campus,name="campus"),
   path("governingbody/",views.governingbody,name="governingbody"),
   path("pta/",views.pta,name="pta"),
   path("adminstaff/", views.adminstaff, name="adminstaff"),
   path("collegecommittee/", views.collegecommittee, name="collegecommittee"),
   path("principaldesk/",views.principaldesk,name="principaldesk"),
   path('courses/',views.courses,name="courses"),
   path('ugc/',views.ugc,name="ugc"),
   path("college_union/",views.collegeunion,name="collegeunion"),
   path("ourcollege/",views.ourcollege,name="ourcollege"),
   path("Contactus/",views.contactus,name="contactus"),
   path("csefaculty/",views.csefaculty,name="csefaculty"),
   path("csevission/",views.csevission,name="csevission"),
   path("cseEvents/",views.cseevents,name="cseevents"),
   path("newsemester/",views.newsemester,name="newsemester"),
   path("applicationform/",views.application,name="application"),
   path("courseselection/",views.courseselection,name="course"),
   path("facultycourseselection/",views.facultycourse,name="facultycourse"),
   path("semesterupdate/<str:username>/",views.semformupdate,name="semformupdate"),
   path("courseupdate/<str:username>/",views.cousre_update,name="course_update"),
   path("applicationapproval/",views.tutorapproval,name="tutorapproval"),
   path("attendance_faculty/",views.attendance_faculty,name="attendance_faculty"),
   path("faculty/profile-correction/", views.faculty_profile_correction, name="faculty_profile_correction"),
   path("faculty/correction-approvals/", views.faculty_correction_approvals, name="faculty_correction_approvals"),
   path("faculty/registration-approvals/", views.faculty_registration_approvals, name="faculty_registration_approvals"),
   path("csehod/",views.csehod,name="csehod"),
   path('csefacilities/',views.csefacilities,name='csefacilities'),
   path('csepublications/',views.csepublications,name='csepublications'),
   path('cseplacement/',views.cseplacement,name='cseplacement'),
   path('cseclubs/',views.cseclubs,name='cseclubs'),
   path('ecehod/',views.ecehod,name='ecehod'),
   path('ecefaculty/',views.ece_faculty,name="ecefaculty"),
   path('ecefacilities/',views.ecefacilities,name='ecefacilities'),
   path('ecepublications/',views.ecepublications,name='ecepublications'),
   path('ecevission/',views.ecevission,name="ecevission"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
