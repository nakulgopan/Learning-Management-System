"""Student batches (4-year programmes) and the tutor of each batch."""
import re
from datetime import date

COURSE_YEARS = 4


def current_batch_year(today=None):
    """Admission year of the batch that is in its first year now (academic year starts in June)."""
    today = today or date.today()
    return today.year if today.month >= 6 else today.year - 1


def label(year):
    """'2023' -> '2023 - 2027'."""
    try:
        y = int(year)
    except (TypeError, ValueError):
        return ''
    return f'{y} - {y + COURSE_YEARS}'


def options(today=None):
    """[(value, label)] for the batches that are studying now (plus the batch that just finished) and the next intake."""
    cur = current_batch_year(today)
    return [(str(y), label(y)) for y in range(cur + 1, cur - COURSE_YEARS - 1, -1)]


def valid_year(value):
    value = str(value or '').strip()
    return value if value.isdigit() and len(value) == 4 and 1990 <= int(value) <= 2100 else ''


def student_year(student):
    """Admission year of a student, from the admission no. (CSE/2022/023) or university no. (KDR22CS012)."""
    m = re.search(r'(?<!\d)(19|20)\d{2}(?!\d)', getattr(student, 'adm_no', '') or '')
    if m:
        return m.group(0)
    m = re.search(r'[A-Za-z]{2,4}(\d{2})', getattr(student, 'univ_no', '') or '')
    return str(2000 + int(m.group(1))) if m else ''


def make_single_tutor(faculty):
    """One tutor per department and batch: whoever held it before loses the Tutor role (their other roles stay).
    Returns the names of the faculty who were replaced."""
    from djangoapp import roles
    if not faculty.has_role('Tutor') or not faculty.tutor_batch:
        return []
    replaced = []
    for other in roles.with_role('Tutor', f_branch=faculty.f_branch):
        if other.pk != faculty.pk and other.tutor_batch == faculty.tutor_batch:
            roles.remove_role(other, 'Tutor')
            replaced.append(f'{other.f_fname} {other.f_lname}'.strip())
    return replaced

# ---------------------------------------------------------------- Dean (one per programme level)
DEAN_CATEGORIES = (('UG', 'UG (B.Tech)'), ('PG', 'PG (M.Tech)'), ('PhD', 'Ph.D.'))


def dean_label(code):
    return dict(DEAN_CATEGORIES).get(code, '')


def valid_dean_category(value):
    value = (value or '').strip()
    return value if value in dict(DEAN_CATEGORIES) else ''


def make_single_dean(faculty):
    """One Dean for each of UG / PG / PhD: whoever held it before loses the Dean role (their other roles stay)."""
    from djangoapp import roles
    if not faculty.has_role('Dean') or not faculty.dean_category:
        return []
    replaced = []
    for other in roles.with_role('Dean'):
        if other.pk != faculty.pk and other.dean_category == faculty.dean_category:
            roles.remove_role(other, 'Dean')
            replaced.append(f'{other.f_fname} {other.f_lname}'.strip())
    return replaced
