import os
import sys

# Ensure project root is on path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')

import django
django.setup()

from myapp.models import TrafficFine

count = TrafficFine.objects.count()
print(f'TrafficFine count: {count}')
print('Sample rows:')
for f in TrafficFine.objects.all()[:10]:
    print(f.id, f.violation_name, f.fine_amount, f.legal_reference)
 