import csv
from django.core.management.base import BaseCommand
from myapp.models import TrafficFine


class Command(BaseCommand):
    help = 'Import traffic fines from CSV file'

    def handle(self, *args, **kwargs):
        file_path = 'indian_traffic_fines.csv'

        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

            count = 0
            for row in reader:
                TrafficFine.objects.create(
                    violation_name=row['violation_name'],
                    description=row['description'],
                    fine_amount=int(row['fine_amount_inr']),  # 🔥 FIX
                    additional_penalty=row['additional_penalty'],
                    legal_reference=row['legal_reference']
                )
                count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully imported {count} traffic fines')
        )
