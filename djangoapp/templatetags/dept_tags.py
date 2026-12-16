from django import template

from djangoapp.models import Programme

register = template.Library()


@register.inclusion_tag('includes/dept_programmes.html')
def dept_programmes(dept_code):
    """UG / PG programme panel for a department."""
    from djangoapp.programmes_seed import seed_programmes
    if not Programme.objects.exists():
        seed_programmes()
    items = Programme.for_dept(dept_code)
    return {
        'dept_code': dept_code,
        'ug': [p for p in items if p.level == 'UG'],
        'pg': [p for p in items if p.level == 'PG'],
        'phd': [p for p in items if p.level == 'PHD'],
    }
