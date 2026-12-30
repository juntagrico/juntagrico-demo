import datetime
from io import StringIO
from tempfile import TemporaryDirectory

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.core.management import call_command
from django.test import TestCase, TransactionTestCase, override_settings

from juntagrico.entity.member import Member
from juntagrico_billing.models.bill import BusinessYear
from juntagrico_billing.models.payment import PaymentType
from juntagrico_billing.models.settings import Settings as BillingSettings


class ResetCommandTests(TransactionTestCase):
    def test_resets_database_and_creates_demo_data(self):
        user_model = get_user_model()
        user_model.objects.create_user(username="old-user", password="old-password")

        with TemporaryDirectory() as internal_files:
            storages = {
                **settings.STORAGES,
                "internal": {
                    "BACKEND": "django.core.files.storage.FileSystemStorage",
                    "OPTIONS": {"location": internal_files},
                },
            }
            with override_settings(STORAGES=storages):
                call_command("reset", stdout=StringIO())

        self.assertFalse(user_model.objects.filter(username="old-user").exists())
        admin = user_model.objects.get(username="admin")
        self.assertEqual(admin.email, "admin@admin.admin")
        self.assertTrue(admin.is_superuser)
        self.assertTrue(Member.objects.filter(email="boro.sadler@juntagrico.juntagrico").exists())

        site = Site.objects.first()
        self.assertEqual(site.domain, settings.ALLOWED_HOSTS[0])
        self.assertEqual(site.name, "Juntagrico Demo")
        self.assertTrue(
            BusinessYear.objects.filter(name=str(datetime.date.today().year)).exists()
        )
        self.assertTrue(BillingSettings.objects.exists())
        self.assertTrue(PaymentType.objects.filter(name="Bankkonto").exists())


class GenerateBillingTestDataCommandTests(TestCase):
    def test_loads_fixture_and_creates_current_business_year(self):
        call_command("generate_billing_testdata", stdout=StringIO())

        year = datetime.date.today().year
        business_year = BusinessYear.objects.get(name=str(year))
        self.assertEqual(business_year.start_date, datetime.date(year, 1, 1))
        self.assertEqual(business_year.end_date, datetime.date(year, 12, 31))

        billing_settings = BillingSettings.objects.get()
        self.assertEqual(billing_settings.debtor_account, "1100")
        self.assertEqual(billing_settings.default_paymenttype.name, "Bankkonto")
        self.assertFalse(hasattr(settings, "TMP_DISABLE_EMAILS"))
