"""Default UG programmes for every department (PG programmes are added later from admin)."""
from djangoapp.departments import DEPARTMENTS
from djangoapp.models import Programme

# Intake figures already published on the Courses page; other departments are left blank.
KNOWN_INTAKE = {'CSE': '90', 'CE': '90', 'EEE': '90', 'EC': '90', 'ME': '90',
                'AUT': '60', 'BT': '60', 'EIE': '60', 'AVS': '30', 'ELC': '30', 'ENE': '30', 'FE': '30', 'AIDS': '30', 'IOT': '30', 'CYS': '30'}


def seed_programmes():
    """Create the UG programme of each department if it does not exist. Returns count created."""
    created = 0
    for order, dept in enumerate(DEPARTMENTS):
        if dept['code'] == 'AS':        # Applied Science is the first-year department
            continue
        _, was_created = Programme.objects.get_or_create(
            dept_code=dept['code'], level='UG', name=f"B.Tech in {dept['name']}",
            defaults={
                'duration': '4 years',
                'intake': KNOWN_INTAKE.get(dept['code'], ''),
                'order': order,
            },
        )
        created += int(was_created)
    return created
