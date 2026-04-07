import os
from django.core.management.base import BaseCommand
from myapp.models import TrafficFine
import csv

class Command(BaseCommand):
    help = 'Import traffic fines from CSV'

    def handle(self, *args, **kwargs):
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        csv_path = os.path.join(base_dir, 'traffic fine', 'indian_traffic_fines.csv')

        with open(csv_path, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                TrafficFine.objects.create(
                    violation_name=row['violation_name'],
                    fine_amount=row['fine_amount']
                )

        self.stdout.write(self.style.SUCCESS('Traffic fines imported successfully'))
