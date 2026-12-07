from django.core.management.base import BaseCommand

from modules.circles.models import Circle


class Command(BaseCommand):
    help = "Create a small set of demo Kijiji Circles. Safe to run repeatedly."

    def handle(self, *args, **options):
        circles = (
            ("Expecting Together", "A welcoming peer circle for people preparing for birth and early parenthood."),
            ("New Parents", "Share questions and everyday experiences from the first months of parenting."),
            ("Community Supporters", "A space for partners and trusted supporters to learn how to help."),
        )
        for name, description in circles:
            circle, created = Circle.objects.get_or_create(
                slug=name.lower().replace(" ", "-"),
                defaults={"name": name, "description": description},
            )
            action = "Created" if created else "Already exists"
            self.stdout.write(f"{action}: {circle.name}")
