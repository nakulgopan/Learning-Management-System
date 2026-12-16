from django.core.management.base import BaseCommand

from djangoapp.programmes_seed import seed_programmes


class Command(BaseCommand):
    help = 'Create the default UG programme for every department (safe to run again).'

    def handle(self, *args, **options):
        self.stdout.write(f'Created {seed_programmes()} UG programme(s).')
