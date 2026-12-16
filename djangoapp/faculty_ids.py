"""Faculty ID helpers.

IDs look like ``F-KDR-002CS``: a college-wide running number (not per department),
issued oldest joining date first, followed by a 2-letter department code.
New registrations take the next number after the highest one already issued.
"""
import re
import uuid
from datetime import date, datetime

from djangoapp.models import faculty_login

JOIN_DATE_FORMATS = ('%d/%m/%Y', '%d-%m-%Y', '%Y-%m-%d')

# Department suffix at the end of the ID.
from djangoapp.departments import DEPT_SUFFIX  # noqa: E402  (one list for all departments)

ID_PATTERN = re.compile(r'^F-KDR-(\d{3,})([A-Z]{2})$')


def parse_join_date(value):
    text = (value or '').strip()
    for fmt in JOIN_DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def format_join_date(value):
    parsed = parse_join_date(value)
    return parsed.strftime('%d/%m/%Y') if parsed else None


def make_faculty_id(number, branch):
    return f'F-KDR-{number:03d}{DEPT_SUFFIX.get(branch, branch[:2].upper())}'


PENDING_PREFIX = 'PENDING-'


def pending_faculty_id():
    """Unique placeholder kept until the final approval issues the real ID."""
    return f'{PENDING_PREFIX}{uuid.uuid4().hex[:8].upper()}'


def next_faculty_id(branch):
    highest = 0
    for faculty_id in faculty_login.objects.values_list('Faculty_id', flat=True):
        match = ID_PATTERN.match((faculty_id or '').strip().upper())
        if match:
            highest = max(highest, int(match.group(1)))
    return make_faculty_id(highest + 1, branch)


def resequence_faculty_ids():
    """Renumber every faculty ID college-wide by joining date (oldest first).

    Returns a list of (name, old_id, new_id). Usernames are left unchanged so
    logged-in sessions keep working.
    """
    people = list(faculty_login.objects.all())
    people.sort(key=lambda p: (parse_join_date(p.join_date) or date.min, str(p.pk)))

    # Free the unique IDs first so renumbering can never collide.
    for index, person in enumerate(people, start=1):
        faculty_login.objects.filter(pk=person.pk).update(Faculty_id=f'TMP{index}')

    changes = []
    for index, person in enumerate(people, start=1):
        new_id = make_faculty_id(index, person.f_branch)
        faculty_login.objects.filter(pk=person.pk).update(Faculty_id=new_id)
        changes.append((f'{person.f_fname} {person.f_lname}', person.Faculty_id, new_id))
    return changes
