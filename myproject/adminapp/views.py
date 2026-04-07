from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse

def admin_dashboard(request):
    return JsonResponse({
        "message": "Admin Dashboard Working"
    })

def manage_users(request):
    return JsonResponse({
        "message": "Manage Users API"
    })
