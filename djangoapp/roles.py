"""Faculty can hold several roles at once (e.g. Tutor + Exam Cell Coordinator).

The first / most important role is stored in faculty_login.special_responsibility and any others in
faculty_login.extra_roles, so older code that reads special_responsibility keeps working.
"""
from djangoapp.models import faculty_login

# Highest first: this decides which role is the "main" one.
PRIORITY = ['Principal', 'Vice Principal', 'HoD', 'Dean', 'IQAC Coordinator', 'Placement Officer',
            'Exam Cell Coordinator', 'Timetable Coordinator', 'Tutor']


def ordered(roles):
    roles = [r for r in dict.fromkeys(roles) if r and r != 'None']
    return sorted(roles, key=lambda r: PRIORITY.index(r) if r in PRIORITY else len(PRIORITY))


def set_roles(faculty, roles):
    """Store a list of roles on the faculty member (does not call save())."""
    roles = ordered(roles)
    faculty.special_responsibility = roles[0] if roles else 'None'
    faculty.extra_roles = ','.join(roles[1:])
    if 'Tutor' not in roles:
        faculty.tutor_batch = ''
    if 'Dean' not in roles:
        faculty.dean_category = ''
    return faculty


def remove_role(faculty, role):
    set_roles(faculty, [r for r in faculty.all_roles if r != role])
    faculty.save()


def with_role(role, **filters):
    """Approved faculty who hold `role` (main or additional)."""
    return [f for f in faculty_login.objects.filter(approval_status='approved', **filters) if f.has_role(role)]


def first_with_role(role, **filters):
    found = with_role(role, **filters)
    return found[0] if found else None


def approver_role(faculty):
    """'Principal', 'HoD' or '' - which approvals this person can give."""
    if faculty.has_role('Principal'):
        return 'Principal'
    if faculty.has_role('HoD'):
        return 'HoD'
    return ''
