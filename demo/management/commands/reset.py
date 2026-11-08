from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.contrib.sites.models import Site


class Command(BaseCommand):
    help = 'Reset the app to a clean demo state'

    def handle(self, *args, **options):
        # Flush database
        self.stdout.write('Flushing database...')
        call_command('flush', '--noinput')

        # Migrate database
        self.stdout.write('Migrating database...')
        call_command('migrate', '--noinput')

        # 2. Create admin user
        self.stdout.write('Creating admin user...')
        call_command(
            'createadmin',
            '--noinput',
            '--email', 'admin@admin.admin',
            '--username', 'admin',
        )

        # 3. Generate test data
        self.stdout.write('Generating test data...')
        call_command('generate_testdata')
        call_command('generate_billing_testdata')

        self.stdout.write('Generating depot list...')
        call_command('generate_depot_list', '--no-future')

        # 4. Update site settings
        self.stdout.write('Updating site settings...')
        site = Site.objects.first()
        if site:
            site.domain = (settings.ALLOWED_HOSTS or ['demo.juntagrico.app'])[0]
            site.name = 'Juntagrico Demo'
            site.save()

        self.stdout.write(self.style.SUCCESS('Reset complete'))
