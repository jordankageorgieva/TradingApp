
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission


class Command(BaseCommand):
    help = 'Create default application groups'

    def handle(self, *args, **options):

        group_names = ['Admin', 'Trader', 'ReadOnly']

        for name in group_names:
            group, created = Group.objects.get_or_create(
                name=name
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Created group: {name}'
                    )
                )
            else:
                self.stdout.write(
                    f'Group already exists: {name}'
                )
