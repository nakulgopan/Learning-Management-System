"""Login chooser and the Department / Exam Cell portals.

/admin/                      -> chooser: Admin login | Department login | Exam Cell login
/admin/departments/          -> every department
/admin/department/<slug>/    -> login page of that department
/admin/exam-cell/            -> Exam Cell login page
/portal/department/...       -> department office (faculty page, duties, activities)
/portal/exam-cell/...        -> Exam Cell (exam duties, exam notices)
/admin/logins/               -> college admin sets the usernames / passwords
"""
import secrets
import string
from datetime import datetime

from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.shortcuts import redirect, render

from djangoapp import batches
from djangoapp import roles as rolelib
from djangoapp.departments import BY_CODE as DEPT_BY_CODE, BY_SLUG as DEPT_BY_SLUG, DEPARTMENTS, DEPT_BRANCH_CODES, department_url
from djangoapp.models import (
    DeptActivity, DutyAssignment, Notice, PortalAccount, faculty_login,
)

SESSION_KEYS = ('portal_id', 'portal_role', 'portal_dept', 'portal_user')


# ----------------------------------------------------------------------------- helpers
def current_portal(request, role=None):
    """The signed-in PortalAccount (optionally of one role) or None."""
    pk = request.session.get('portal_id')
    if not pk:
        return None
    try:
        acc = PortalAccount.objects.filter(pk=pk).first()
    except Exception:
        acc = None
    if acc is None or (role and acc.role != role):
        return None
    return acc


def _sign_in(request, acc):
    for key in SESSION_KEYS:
        request.session.pop(key, None)
    request.session['portal_id'] = str(acc.pk)
    request.session['portal_role'] = acc.role
    request.session['portal_dept'] = acc.dept_code
    request.session['portal_user'] = acc.username


def _home_for(acc):
    return 'dept_portal' if acc.role == 'dept' else 'exam_portal'


def _parse_date(value):
    try:
        return datetime.strptime((value or '').strip(), '%Y-%m-%d').date()
    except ValueError:
        return None


def _faculty_accounts(dept_code=None):
    """Approved faculty accounts (of one department, or everybody for the Exam Cell)."""
    qs = faculty_login.objects.filter(approval_status='approved').order_by('f_fname', 'f_lname')
    if dept_code:
        branch = DEPT_BRANCH_CODES.get(dept_code)
        if not branch:
            return qs.none()
        qs = qs.filter(f_branch=branch)
    return qs


def _full_name(f):
    title = (getattr(f, 'title', '') or '').strip()
    base = f'{f.f_fname} {f.f_lname}'.strip()
    return f'{title}{"" if title.endswith(".") else "."} {base}' if title and title != 'Select' else base


def _random_password(n=10):
    alphabet = string.ascii_letters.replace('l', '').replace('I', '').replace('O', '') + '23456789'
    return ''.join(secrets.choice(alphabet) for _ in range(n))


def _ctx(request, acc, active, **extra):
    base = {
        'portal': acc,
        'portal_role': acc.role,
        'portal_title': (DEPT_BY_CODE[acc.dept_code]['name'] if acc.role == 'dept' and acc.dept_code in DEPT_BY_CODE
                         else 'Exam Cell'),
        'portal_user': acc.username,
        'active': active,
    }
    base.update(extra)
    return base


# ----------------------------------------------------------------------------- secret key before every login
KEY_FLAG = 'login_key_ok'


def _generate_key(length=16):
    alphabet = string.ascii_uppercase + string.digits
    return 'GEC-' + ''.join(secrets.choice(alphabet) for _ in range(length))


def key_gate(request):
    """None when the secret key was already entered; otherwise a redirect to the key page."""
    if request.session.get(KEY_FLAG):
        return None
    from urllib.parse import quote
    return redirect(f"/admin/secret/?next={quote(request.get_full_path())}")


def _safe_next(value):
    value = value or ''
    if value.startswith('/admin/') and not value.startswith('//') and '\\' not in value:
        return value
    return '/admin/'


def login_secret(request):
    """Ask for the secret key before the Admin / Department / Exam Cell login form is shown."""
    from djangoapp.models import LoginSecret
    nxt = _safe_next(request.GET.get('next') or request.POST.get('next'))
    if request.method == 'POST':
        entered = (request.POST.get('secret_key') or '').strip()
        if entered and check_password(entered, LoginSecret.get_solo().key_hash):
            request.session[KEY_FLAG] = True
            return redirect(nxt)
        messages.error(request, 'Invalid secret key.')
    from djangoapp.biometric import bio_available
    return render(request, 'portal_secret.html', {'next': nxt, 'bio_available': bio_available()})


def _superadmin_ok(request):
    from djangoapp.models import SuperAdminConfig
    cfg = SuperAdminConfig.get_solo()
    username = (request.POST.get('username') or '').strip()
    password = request.POST.get('password') or ''
    return username == cfg.username and secrets.compare_digest(password.encode(), (cfg.password or '').encode())


def login_secret_recover(request):
    """Forgot the login secret key: the superadmin can regenerate it (shown once)."""
    from djangoapp.models import LoginSecret
    new_key = ''
    if request.method == 'POST':
        if _superadmin_ok(request):
            new_key = _generate_key()
            LoginSecret.get_solo().set_key(new_key)
            request.session.pop(KEY_FLAG, None)
        else:
            messages.error(request, 'Superadmin username or password is incorrect.')
    return render(request, 'portal_secret_recover.html', {
        'title': 'Forgot the login secret key?',
        'lead': 'Enter the superadmin username and password to generate a new secret key for the Admin, Department and Exam Cell logins. The old key stops working.',
        'new_key': new_key, 'back_url': '/admin/secret/', 'back_label': 'Back to secret key',
        'button': 'Regenerate secret key',
    })


def superadmin_secret_recover(request):
    """Forgot the superadmin secret key: regenerate it with the superadmin username and password."""
    from djangoapp.models import SuperAdminConfig
    from djangoapp.views import _admin_required
    if not _admin_required(request):
        return redirect('admin_login')
    new_key = ''
    if request.method == 'POST':
        if _superadmin_ok(request):
            new_key = _generate_key(20)
            cfg = SuperAdminConfig.get_solo()
            cfg.secret_key = new_key
            cfg.save()
            for k in ('is_superadmin', 'superadmin_secret_ok', 'superadmin_username'):
                request.session.pop(k, None)
        else:
            messages.error(request, 'Superadmin username or password is incorrect.')
    return render(request, 'portal_secret_recover.html', {
        'title': 'Forgot the superadmin secret key?',
        'lead': 'Enter the superadmin username and password to generate a new superadmin secret key. The old key stops working.',
        'new_key': new_key, 'back_url': '/admin/superadmin/', 'back_label': 'Back to superadmin',
        'button': 'Regenerate superadmin secret key',
    })



# ----------------------------------------------------------------------------- login pages
def login_chooser(request):
    """/admin/ - choose Admin, Department or Exam Cell login."""
    if request.session.get('is_college_admin') is True:
        return redirect('admin_dashboard')
    acc = current_portal(request)
    if acc:
        return redirect(_home_for(acc))
    request.session.pop(KEY_FLAG, None)      # the key is asked again for every new login
    return render(request, 'portal_chooser.html')


def department_choose(request):
    """Every department; click one to get its login page."""
    gate = key_gate(request)
    if gate:
        return gate
    rows = [{'dept': d, 'url': f"/admin/department/{d['slug']}/"} for d in DEPARTMENTS]
    return render(request, 'portal_departments.html', {'rows': rows})


def _do_login(request, role, dept_code):
    username = (request.POST.get('username') or '').strip()
    password = request.POST.get('password') or ''
    acc = PortalAccount.objects.filter(username=username, role=role, dept_code=dept_code).first()
    if acc and check_password(password, acc.password_hash):
        _sign_in(request, acc)
        request.session.pop(KEY_FLAG, None)
        return acc
    return None


def department_login(request, slug):
    dept = DEPT_BY_SLUG.get(slug)
    if dept is None:
        from django.http import Http404
        raise Http404('Unknown department')
    acc = current_portal(request, 'dept')
    if not acc:
        gate = key_gate(request)
        if gate:
            return gate
    if acc and acc.dept_code == dept['code']:
        return redirect('dept_portal')
    if request.method == 'POST':
        acc = _do_login(request, 'dept', dept['code'])
        if acc:
            return redirect('dept_portal')
        messages.error(request, 'Invalid username or password for this department.')
    return render(request, 'portal_login.html', {
        'title': f"{dept['name']} - Department login",
        'heading': dept['name'],
        'sub': 'Department login: faculty page, duties and departmental activities',
        'back_url': '/admin/departments/', 'back_label': 'All departments',
        'icon': 'bi-building',
    })


def exam_login(request):
    acc = current_portal(request, 'exam')
    if acc:
        return redirect('exam_portal')
    gate = key_gate(request)
    if gate:
        return gate
    if request.method == 'POST':
        acc = _do_login(request, 'exam', '')
        if acc:
            return redirect('exam_portal')
        messages.error(request, 'Invalid Exam Cell username or password.')
    return render(request, 'portal_login.html', {
        'title': 'Exam Cell login',
        'heading': 'Exam Cell',
        'sub': 'Exam duties and exam notices',
        'back_url': '/admin/', 'back_label': 'All logins',
        'icon': 'bi-journal-check',
    })


def portal_logout(request):
    for key in SESSION_KEYS:
        request.session.pop(key, None)
    return redirect('admin_login')


# ----------------------------------------------------------------------------- department portal
def _dept_required(request):
    acc = current_portal(request, 'dept')
    return acc


def dept_portal(request):
    acc = _dept_required(request)
    if not acc:
        return redirect('admin_login')
    code = acc.dept_code
    return render(request, 'portal_dashboard.html', _ctx(
        request, acc, 'dashboard',
        faculty_count=_faculty_accounts(code).count(),
        duty_count=DutyAssignment.objects.filter(scope='dept', dept_code=code).count(),
        activity_count=DeptActivity.objects.filter(dept_code=code).count(),
        recent_duties=DutyAssignment.objects.filter(scope='dept', dept_code=code)[:5],
        recent_activities=DeptActivity.objects.filter(dept_code=code)[:5],
        public_url=department_url(DEPT_BY_CODE[code]),
    ))


def _duty_page(request, acc, scope):
    """Shared duty assignment page (department duties or exam duties)."""
    dept_code = acc.dept_code if scope == 'dept' else ''
    back = 'dept_duties' if scope == 'dept' else 'exam_duties'
    accounts = list(_faculty_accounts(dept_code or None))

    if request.method == 'POST':
        action = request.POST.get('action', 'add')
        if action == 'delete':
            DutyAssignment.objects.filter(pk=request.POST.get('duty_id'), scope=scope, dept_code=dept_code).delete()
            messages.success(request, 'Duty removed.')
            return redirect(back)
        title = (request.POST.get('title') or '').strip()
        picked = faculty_login.objects.filter(pk=request.POST.get('faculty_id')).first() if request.POST.get('faculty_id') else None
        if picked and picked not in accounts:
            picked = None
        name = _full_name(picked) if picked else (request.POST.get('faculty_name') or '').strip()
        if not title or not name:
            messages.error(request, 'Choose a faculty member and enter the duty.')
        else:
            DutyAssignment.objects.create(
                scope=scope, dept_code=dept_code, faculty_name=name,
                faculty_email=picked.f_email if picked else '',
                title=title, duty_date=_parse_date(request.POST.get('duty_date')),
                venue=(request.POST.get('venue') or '').strip(),
                details=(request.POST.get('details') or '').strip(),
                assigned_by=acc.username,
            )
            messages.success(request, f'Duty assigned to {name}.')
        return redirect(back)

    duties = DutyAssignment.objects.filter(scope=scope, dept_code=dept_code)
    return render(request, 'portal_duties.html', _ctx(
        request, acc, 'duties',
        scope=scope, duties=duties, accounts=[{'pk': f.pk, 'name': _full_name(f), 'meta': f.role if f.role != 'Select' else ''} for f in accounts],
        page_title='Assign duty' if scope == 'dept' else 'Exam duties',
        lead=('Give a duty to a faculty member of your department. They see it on their dashboard.' if scope == 'dept'
              else 'Assign invigilation and other exam duties to any faculty member. They see it on their dashboard.'),
    ))


def dept_duties(request):
    acc = _dept_required(request)
    if not acc:
        return redirect('admin_login')
    return _duty_page(request, acc, 'dept')


def dept_activities(request):
    acc = _dept_required(request)
    if not acc:
        return redirect('admin_login')
    code = acc.dept_code
    if request.method == 'POST':
        if request.POST.get('action') == 'delete':
            DeptActivity.objects.filter(pk=request.POST.get('activity_id'), dept_code=code).delete()
            messages.success(request, 'Activity removed.')
        else:
            title = (request.POST.get('title') or '').strip()
            if not title:
                messages.error(request, 'Activity title is required.')
            else:
                category = request.POST.get('category')
                DeptActivity.objects.create(
                    dept_code=code, title=title,
                    category=category if category in dict(DeptActivity.CATEGORIES) else 'other',
                    activity_date=_parse_date(request.POST.get('activity_date')),
                    venue=(request.POST.get('venue') or '').strip(),
                    description=(request.POST.get('description') or '').strip(),
                )
                messages.success(request, 'Activity published on the department Events page.')
        return redirect('dept_activities')
    return render(request, 'portal_activities.html', _ctx(
        request, acc, 'activities',
        activities=DeptActivity.objects.filter(dept_code=code),
        categories=DeptActivity.CATEGORIES,
        public_url=department_url(DEPT_BY_CODE[code]) + 'events/',
    ))


def dept_placements(request):
    from djangoapp.models import PlacementActivity
    acc = _dept_required(request)
    if not acc:
        return redirect('admin_login')
    code = acc.dept_code
    if request.method == 'POST':
        if request.POST.get('action') == 'delete':
            PlacementActivity.objects.filter(pk=request.POST.get('placement_id'), dept_code=code).delete()
            messages.success(request, 'Placement activity removed.')
        else:
            title = (request.POST.get('title') or '').strip()
            if not title:
                messages.error(request, 'Title is required.')
            else:
                kind = request.POST.get('kind')
                selected = (request.POST.get('students_selected') or '').strip()
                PlacementActivity.objects.create(
                    dept_code=code, title=title,
                    kind=kind if kind in dict(PlacementActivity.KINDS) else 'other',
                    company=(request.POST.get('company') or '').strip(),
                    activity_date=_parse_date(request.POST.get('activity_date')),
                    roles=(request.POST.get('roles') or '').strip(),
                    package=(request.POST.get('package') or '').strip(),
                    students_selected=int(selected) if selected.isdigit() else None,
                    venue=(request.POST.get('venue') or '').strip(),
                    description=(request.POST.get('description') or '').strip(),
                )
                messages.success(request, 'Placement activity published on the department Placement page.')
        return redirect('dept_placements')
    return render(request, 'portal_placements.html', _ctx(
        request, acc, 'placements',
        placements=PlacementActivity.objects.filter(dept_code=code),
        kinds=PlacementActivity.KINDS,
        public_url=department_url(DEPT_BY_CODE[code]) + 'placement/',
    ))


# ----------------------------------------------------------------------------- exam cell portal
def _exam_required(request):
    return current_portal(request, 'exam')


def exam_portal(request):
    acc = _exam_required(request)
    if not acc:
        return redirect('admin_login')
    return render(request, 'portal_dashboard.html', _ctx(
        request, acc, 'dashboard',
        faculty_count=_faculty_accounts().count(),
        duty_count=DutyAssignment.objects.filter(scope='exam').count(),
        recent_duties=DutyAssignment.objects.filter(scope='exam')[:5],
        notice_count=Notice.objects.count(),
    ))


def exam_duties(request):
    acc = _exam_required(request)
    if not acc:
        return redirect('admin_login')
    return _duty_page(request, acc, 'exam')


def exam_notices(request):
    acc = _exam_required(request)
    if not acc:
        return redirect('admin_login')
    if request.method == 'POST':
        title = (request.POST.get('title') or '').strip()
        if not title:
            messages.error(request, 'Title is required.')
        else:
            if not title.lower().startswith('exam'):
                title = f'Exam: {title}'
            Notice.objects.create(title=title, pdf_file=request.FILES.get('pdf_file'),
                                  apply_link=(request.POST.get('apply_link') or '').strip() or None,
                                  is_employment=False)
            messages.success(request, 'Exam notice published on the Notices page.')
        return redirect('exam_notices')
    exam = [n for n in Notice.objects.all() if (n.title or '').lower().startswith('exam')]
    return render(request, 'portal_exam_notices.html', _ctx(request, acc, 'notices', notices=exam))


# ----------------------------------------------------------------------------- college admin: manage the logins
def admin_portal_accounts(request):
    from djangoapp.views import _admin_required
    if not _admin_required(request):
        return redirect('admin_login')

    if request.method == 'POST':
        role = request.POST.get('role')
        code = (request.POST.get('dept_code') or '').upper() if role == 'dept' else ''
        if role not in ('dept', 'exam') or (role == 'dept' and code not in DEPT_BY_CODE):
            messages.error(request, 'Invalid login.')
            return redirect('admin_portal_accounts')
        username = (request.POST.get('username') or '').strip()
        password = request.POST.get('password') or ''
        label = DEPT_BY_CODE[code]['name'] if role == 'dept' else 'Exam Cell'
        if request.POST.get('action') == 'delete':
            PortalAccount.objects.filter(role=role, dept_code=code).delete()
            messages.success(request, f'{label} login removed.')
            return redirect('admin_portal_accounts')
        if not username or ' ' in username:
            messages.error(request, 'Enter a username without spaces.')
            return redirect('admin_portal_accounts')
        taken = PortalAccount.objects.filter(username=username).exclude(role=role, dept_code=code).exists()
        if taken:
            messages.error(request, f'The username "{username}" is already used by another login.')
            return redirect('admin_portal_accounts')
        acc = PortalAccount.objects.filter(role=role, dept_code=code).first()
        generated = ''
        if not password:
            if acc and acc.username == username:
                messages.success(request, f'{label}: nothing changed (leave the password blank to keep it).')
                return redirect('admin_portal_accounts')
            password = generated = _random_password()
        if acc is None:
            acc = PortalAccount(role=role, dept_code=code)
        acc.username = username
        acc.password_hash = make_password(password)
        acc.save()
        if generated:
            messages.success(request, f'{label} login saved. Username: {username} - generated password: {generated} (shown only once).')
        else:
            messages.success(request, f'{label} login saved.')
        return redirect('admin_portal_accounts')

    existing = {(a.role, a.dept_code): a for a in PortalAccount.objects.all()}
    rows = [{
        'role': 'exam', 'code': '', 'label': 'Exam Cell', 'acc': existing.get(('exam', '')),
        'suggest': 'examcell', 'login_url': '/admin/exam-cell/',
    }]
    for d in DEPARTMENTS:
        rows.append({
            'role': 'dept', 'code': d['code'], 'label': d['name'], 'acc': existing.get(('dept', d['code'])),
            'suggest': f"{d.get('short', d['code']).lower()}_dept", 'login_url': f"/admin/department/{d['slug']}/",
        })
    return render(request, 'admin_portal_accounts.html', {
        'rows': rows, 'admin_username': request.session.get('admin_username', 'Admin'),
        'configured': sum(1 for r in rows if r['acc']), 'total': len(rows),
    })


# ----------------------------------------------------------------------------- faculty roles
ALL_ROLES = ['None', 'Tutor', 'HoD', 'Principal', 'Vice Principal', 'Dean', 'IQAC Coordinator',
             'Placement Officer', 'Exam Cell Coordinator', 'Timetable Coordinator']
# A department office may hand these out to the faculty of its own department.
DEPT_ROLES = ['None', 'Tutor', 'HoD', 'Timetable Coordinator', 'Exam Cell Coordinator']


def _role_label(f, role):
    if role == 'Tutor' and f.tutor_batch:
        return f'Tutor ({batches.label(f.tutor_batch)})'
    if role == 'Dean' and f.dean_category:
        return f'Dean ({batches.dean_label(f.dean_category)})'
    return role


def _roles_page(request, acc=None):
    """Assign faculty roles. acc=None -> college admin (all departments, all roles);
    acc=<dept PortalAccount> -> that department's faculty, limited roles."""
    portal = acc is not None
    dept_code = acc.dept_code if portal else (request.GET.get('dept') or '').upper()
    if dept_code and dept_code not in DEPT_BY_CODE:
        dept_code = ''
    allowed = DEPT_ROLES if portal else ALL_ROLES
    back = 'dept_roles' if portal else 'admin_roles'

    def _redirect():
        if portal or not dept_code:
            return redirect(back)
        return redirect(f"{request.path}?dept={dept_code}")

    scope = _faculty_accounts(dept_code or None) if (portal or dept_code) else _faculty_accounts()

    if request.method == 'POST':
        target = scope.filter(pk=request.POST.get('faculty_id')).first()
        chosen = [r for r in request.POST.getlist('roles') if r in allowed and r != 'None']
        if target is None:
            messages.error(request, 'Faculty member not found in your list.')
            return _redirect()
        current = target.all_roles
        kept = [r for r in current if r not in allowed]          # roles this login may not change
        new_roles = rolelib.ordered(chosen + kept)
        batch = batches.valid_year(request.POST.get('batch')) if 'Tutor' in chosen else target.tutor_batch
        dean = batches.valid_dean_category(request.POST.get('dean_category')) if 'Dean' in chosen else target.dean_category
        if 'Tutor' in chosen and not batch:
            messages.error(request, 'Choose the batch (admission year) this tutor looks after.')
        elif 'Dean' in chosen and not dean:
            messages.error(request, 'Choose the Dean category: UG, PG or Ph.D.')
        elif (new_roles == rolelib.ordered(current)
              and ('Tutor' not in new_roles or batch == target.tutor_batch)
              and ('Dean' not in new_roles or dean == target.dean_category)):
            messages.success(request, f'No change for {_full_name(target)}.')
        else:
            replaced = []
            # One Principal for the college, one HoD per department (they lose only that role).
            for role in ('Principal', 'HoD'):
                if role in chosen:
                    for o in rolelib.with_role(role):
                        if o.pk != target.pk and (role == 'Principal' or o.f_branch == target.f_branch):
                            rolelib.remove_role(o, role)
                            replaced.append(_full_name(o))
            rolelib.set_roles(target, new_roles)
            target.tutor_batch = batch if 'Tutor' in new_roles else ''
            target.dean_category = dean if 'Dean' in new_roles else ''
            target.save()
            tutors_out = batches.make_single_tutor(target)
            deans_out = batches.make_single_dean(target)
            replaced += tutors_out + deans_out
            if new_roles:
                text = f'{_full_name(target)} now holds: ' + ', '.join(_role_label(target, r) for r in new_roles) + '.'
            else:
                text = f'{_full_name(target)} is now without a special role.'
            if replaced:
                text += f' {", ".join(replaced)} no longer hold{"s" if len(replaced) == 1 else ""} the role that was handed over.'
            messages.success(request, text)
        return _redirect()


    rows = []
    for f in scope:
        mine = f.all_roles
        rows.append({
            'pk': f.pk, 'name': _full_name(f), 'faculty_id': f.Faculty_id,
            'dept': DEPT_BY_CODE.get(f.f_branch, {}).get('name', f.f_branch),
            'designation': f.role if f.role != 'Select' else '',
            'roles': mine,
            'role_labels': [_role_label(f, r) for r in mine],
            'fixed_labels': [_role_label(f, r) for r in mine if r not in allowed],   # only the admin can change these
            'batch': f.tutor_batch, 'dean_category': f.dean_category,
        })
    ctx = {
        'rows': rows, 'roles': allowed, 'portal_mode': portal, 'selected_dept': dept_code,
        'batch_options': batches.options(), 'default_batch': str(batches.current_batch_year()),
        'dean_categories': batches.DEAN_CATEGORIES,
        'departments': [{'code': d['code'], 'name': d.get('short', d['code'])} for d in DEPARTMENTS if DEPT_BRANCH_CODES.get(d['code'])],
        'dept_name': DEPT_BY_CODE[dept_code]['name'] if dept_code else 'All departments',
    }
    if portal:
        ctx.update(_ctx(request, acc, 'roles'))
        ctx['portal_mode'] = True
    else:
        ctx['admin_username'] = request.session.get('admin_username', 'Admin')
    return render(request, 'portal_roles.html', ctx)


def dept_roles(request):
    acc = _dept_required(request)
    if not acc:
        return redirect('admin_login')
    return _roles_page(request, acc)


def admin_roles(request):
    from djangoapp.views import _admin_required
    if not _admin_required(request):
        return redirect('admin_login')
    return _roles_page(request, None)


# ----------------------------------------------------------------------------- faculty dashboard helper
def duties_for_faculty(email):
    if not email:
        return []
    return list(DutyAssignment.objects.filter(faculty_email=email))
