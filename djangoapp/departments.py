"""Single list of every department (and its correct spelling) used across the site.

code    - stored on students / faculty (max 6 chars) and used in admin URLs
slug    - public page URL: /department/<slug>/
suffix  - 2-letter ending of the Faculty ID (F-KDR-001CS)
branch  - False for departments that students/faculty cannot be registered into
"""

DEPARTMENTS = [
    {'code': 'CSE', 'name': 'Computer Science and Engineering', 'slug': 'computer-science-and-engineering', 'suffix': 'CS'},
    {'code': 'EEE', 'name': 'Electrical and Electronics Engineering', 'slug': 'electrical-and-electronics-engineering', 'suffix': 'EE'},
    {'code': 'ME', 'name': 'Mechanical Engineering', 'slug': 'mechanical-engineering', 'suffix': 'ME'},
    {'code': 'AUT', 'name': 'Automobile Engineering', 'slug': 'automobile-engineering', 'suffix': 'AU'},
    {'code': 'CE', 'name': 'Civil Engineering', 'slug': 'civil-engineering', 'suffix': 'CE'},
    {'code': 'BT', 'name': 'Biotechnology Engineering', 'slug': 'biotechnology-engineering', 'suffix': 'BT'},
    {'code': 'FE', 'name': 'Forensic Engineering', 'slug': 'forensic-engineering', 'suffix': 'FE'},
    {'code': 'AIDS', 'name': 'Artificial Intelligence and Data Science', 'slug': 'artificial-intelligence-and-data-science', 'suffix': 'AD'},
    {'code': 'IOT', 'name': 'Internet of Things (IoT)', 'slug': 'internet-of-things', 'suffix': 'IO'},
    {'code': 'CYS', 'name': 'Cybersecurity', 'slug': 'cybersecurity', 'suffix': 'CY'},
    {'code': 'EIE', 'name': 'Electronics and Instrumentation Engineering', 'slug': 'electronics-and-instrumentation-engineering', 'suffix': 'EI'},
    {'code': 'AVS', 'name': 'Avionics and Space Electronics', 'slug': 'avionics-and-space-electronics', 'suffix': 'AV'},
    {'code': 'ELC', 'name': 'Electrical and Computer Engineering', 'slug': 'electrical-and-computer-engineering', 'suffix': 'EL'},
    {'code': 'ENE', 'name': 'Energy and Environment Engineering', 'slug': 'energy-and-environment-engineering', 'suffix': 'EN'},
    # Departments that already existed on the site and are kept.
    {'code': 'EC', 'name': 'Electronics and Communication Engineering', 'slug': 'electronics-and-communication-engineering', 'suffix': 'EC', 'short': 'ECE'},
    {'code': 'AS', 'name': 'Applied Science', 'slug': 'applied-science', 'suffix': 'AS', 'branch': False},
]

BY_CODE = {d['code']: d for d in DEPARTMENTS}
BY_SLUG = {d['slug']: d for d in DEPARTMENTS}

# ('Select', 'Select') + every department students / faculty can belong to.
BRANCH_CHOICES = (('Select', 'Select'),) + tuple(
    (d['code'], d['name']) for d in DEPARTMENTS if d.get('branch', True)
)

DEPT_SUFFIX = {d['code']: d['suffix'] for d in DEPARTMENTS}
# Department code -> branch code stored on accounts (None when it has no branch).
DEPT_BRANCH_CODES = {d['code']: (d['code'] if d.get('branch', True) else None) for d in DEPARTMENTS}


def department_url(dept):
    """Public URL of a department page."""
    from django.urls import reverse
    return reverse('department_detail', args=[dept['slug']])
