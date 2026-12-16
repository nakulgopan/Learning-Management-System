from django.core.management.base import BaseCommand

from djangoapp.faculty_ids import resequence_faculty_ids


class Command(BaseCommand):
    help = 'Renumber all Faculty IDs per branch by joining date (oldest first).'

    def handle(self, *args, **options):
        for name, old, new in resequence_faculty_ids():
            self.stdout.write(f'{name}: {old} -> {new}')
        self.stdout.write(self.style.SUCCESS('Faculty IDs re-sequenced by joining date.'))
