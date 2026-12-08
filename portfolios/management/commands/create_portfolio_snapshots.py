
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction

from portfolios.models import Portfolio, PortfolioSnapshot
from portfolios.services import get_portfolio_summary


class Command(BaseCommand):

    help = 'Create daily snapshots for active portfolios'

    def handle(self, *args, **options):

        today = timezone.localdate()

        portfolios = Portfolio.objects.filter(is_active=True)

        created_count = 0

        for portfolio in portfolios:

            summary = get_portfolio_summary(portfolio)

            with transaction.atomic():

                snapshot, created = PortfolioSnapshot.objects.get_or_create(
                    portfolio=portfolio,
                    snapshot_date=today,
                    defaults=summary
                )

            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {created_count} portfolio snapshots.'
            )
        )
