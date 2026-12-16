from djangoapp.departments import DEPARTMENTS, department_url


def department_menu(request):
    """Every department for the website's Department menu."""
    return {'department_menu': [
        {'name': d['name'], 'url': department_url(d)} for d in DEPARTMENTS
    ]}
