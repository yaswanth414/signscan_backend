from django.urls import path
from . import views   # ✅ IMPORTANT
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import *


urlpatterns = [

    path('signup/', views.SignupView.as_view()),
    path('login/', views.LoginView.as_view()),
    path('forgot-password/', views.ForgotPasswordView.as_view()),

    # USER traffic fines
    path('traffic-fines/', views.TrafficFineListView.as_view()),
    path('traffic-fines/<int:pk>/', views.TrafficFineDetailView.as_view()),

    # Traffic signs
    path('traffic-signs/', views.create_traffic_sign),
    path('signs/', views.traffic_sign_list),

    # Quiz
    path('quiz/start/', views.start_quiz),
    path('quiz/answer/', views.submit_answer),
    path('quiz/finish/', views.finish_quiz),
    path('quiz/review/<int:attempt_id>/', views.review_answers),

    # 🔐 Admin login
    path('admin/login/', views.admin_login),

    # 📄 Admin – Traffic fines
    path('admin/traffic-fines/', views.admin_traffic_fine_list),
    path('admin/traffic-fines/add/', views.admin_add_traffic_fine),
    path('admin/traffic-fines/<int:fine_id>/', views.admin_traffic_fine_detail),
    path('admin/traffic-fines/<int:fine_id>/delete/', views.admin_delete_traffic_fine),


    # ADMIN USERS
    path(
        'admin/users/',
        views.admin_user_list
    ),
    path(
        'admin/users/add/',
        views.admin_add_user
    ),
    path(
        'admin/users/<int:user_id>/update/',
        views.admin_update_user
    ),
    path(
        'admin/users/<int:user_id>/delete/',
        views.admin_delete_user
    ),
    path(
    'admin/login-activity/',
    views.admin_login_activity),
    path(
    'admin/quiz-results/',
    views.admin_quiz_results),

    path('admin/fines/<int:fine_id>/', views.admin_update_traffic_fine),

    path('admin/quiz/<int:question_id>/', views.admin_update_quiz_question),

    path('admin/signs/<int:sign_id>/', views.admin_update_traffic_sign),
    path('detect-sign/', views.detect_sign),
    path('detection-history/', views.user_detection_history),
    path('detection-history/<int:user_id>/', views.user_detection_history),
    path('detection-history/<int:detection_id>/delete/', views.delete_detection),
    path('detection-stats/', views.detection_stats),

    path('token/', TokenObtainPairView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    # ADMIN – Monitor detections
    path(
        'admin/detections/',
        views.admin_detection_list
    ),
    path(
        'admin/detections/<int:detection_id>/',
        views.admin_detection_detail
    ),
    path(
        'admin/detections/<int:detection_id>/delete/',
        views.admin_delete_detection
    ),


]
