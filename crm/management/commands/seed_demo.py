import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError

from crm.models import Deal, Lead

SAMPLE_LEADS = [
    ("Asha Patil", "Patil Traders"),
    ("Rohan Mehta", "Mehta Logistics"),
    ("Sneha Kulkarni", "BrightPath Schools"),
    ("Vikram Singh", "Singh Motors"),
    ("Priya Nair", "Coastal Foods"),
    ("Arjun Rao", "Rao Textiles"),
    ("Neha Joshi", "GreenLeaf Organics"),
    ("Karan Shah", "Shah Electronics"),
    ("Meera Iyer", "Iyer Clinics"),
    ("Sahil Verma", "UrbanNest Realty"),
]


class Command(BaseCommand):
    help = "Add sample leads and deals for a user, e.g. python manage.py seed_demo admin"

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        try:
            user = User.objects.get(username=options["username"])
        except User.DoesNotExist:
            raise CommandError(f"No user called {options['username']}")

        statuses = [key for key, _ in Lead.STATUS]
        stages = [key for key, _ in Deal.STAGES]

        for name, company in SAMPLE_LEADS:
            lead = Lead.objects.create(
                name=name,
                company=company,
                email=f"{name.split()[0].lower()}@example.com",
                phone=f"98{random.randint(10000000, 99999999)}",
                status=random.choice(statuses),
                owner=user,
            )
            if lead.status == "qualified" or random.random() < 0.4:
                Deal.objects.create(
                    title=f"{company} deal",
                    value=random.randrange(20000, 500000, 5000),
                    stage=random.choice(stages),
                    lead=lead,
                    owner=user,
                )

        self.stdout.write(self.style.SUCCESS(f"Added sample data for {user.username}"))
