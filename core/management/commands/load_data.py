from pathlib import Path

from django.core.management import BaseCommand, call_command
from django.conf import settings


class Command(BaseCommand):
    help = 'Load database data from data_backup.json'

    def handle(self, *args, **options):
        fixture_path = Path(settings.BASE_DIR) / 'data_backup.json'

        if not fixture_path.exists():
            self.stdout.write(
                self.style.ERROR(f'Fixture not found: {fixture_path}')
            )
            return

        call_command('loaddata', str(fixture_path))

        self.stdout.write(
            self.style.SUCCESS('Database data loaded successfully.')
        )