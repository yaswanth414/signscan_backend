from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.decorators import api_view, permission_classes

from .serializers import SignupSerializer

class SignupView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Signup successful"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from .serializers import LoginSerializer
from .models import LoginActivity
from rest_framework_simplejwt.tokens import RefreshToken


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():
            user = serializer.validated_data['user']

            # save login activity
            LoginActivity.objects.create(
                user=user,
                role="admin" if user.is_staff else "user"
            )

            # 🔐 GENERATE JWT TOKENS
            refresh = RefreshToken.for_user(user)

            return Response({
                "message": "Login successful",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": {
                    "id": user.id,
                    "full_name": user.full_name,
                    "email": user.email,
                    "role": "Admin" if user.is_staff else "User"
                }
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



from rest_framework import generics, filters
from .models import TrafficFine
from .serializers import TrafficFineSerializer


class TrafficFineListView(generics.ListAPIView):
    queryset = TrafficFine.objects.all().order_by('id')
    serializer_class = TrafficFineSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['violation_name']


class TrafficFineDetailView(generics.RetrieveAPIView):
    queryset = TrafficFine.objects.all()
    serializer_class = TrafficFineSerializer




from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from .models import TrafficSign
from .serializers import TrafficSignSerializer


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def create_traffic_sign(request):
    serializer = TrafficSignSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message": "Traffic sign created successfully"},
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import TrafficSign
from .serializers import TrafficSignSerializer


@api_view(['GET'])
def traffic_sign_list(request):
    """
    ?category=regulatory
    ?category=warning
    ?category=informational
    (category illena ALL signs)
    """

    category = request.GET.get('category')

    if category:
        signs = TrafficSign.objects.filter(category=category)
    else:
        signs = TrafficSign.objects.all()

    serializer = TrafficSignSerializer(
        signs,
        many=True,
        context={'request': request}
    )
    return Response(serializer.data)


import random
from django.shortcuts import get_object_or_404


from .models import QuizQuestion, QuizAttempt, QuizAnswer
from .serializers import QuizQuestionSerializer, QuizAnswerReviewSerializer


@api_view(['POST'])
def start_quiz(request):
    questions = list(QuizQuestion.objects.all())
    random.shuffle(questions)
    questions = questions[:12]

    # ✅ Associate with user if logged in
    user = request.user if request.user and request.user.is_authenticated else None

    attempt = QuizAttempt.objects.create(
        user=user,
        total_questions=len(questions)
    )

    serializer = QuizQuestionSerializer(questions, many=True)

    return Response({
        "attempt_id": attempt.id,
        "questions": serializer.data
    })



@api_view(['POST'])
def submit_answer(request):
    attempt_id = request.data.get('attempt_id')
    question_id = request.data.get('question_id')
    selected_option = int(request.data.get('selected_option'))

    attempt = get_object_or_404(QuizAttempt, id=attempt_id)
    question = get_object_or_404(QuizQuestion, id=question_id)

    is_correct = selected_option == question.correct_option

    QuizAnswer.objects.create(
        attempt=attempt,
        question=question,
        selected_option=selected_option,
        is_correct=is_correct
    )

    if is_correct:
        attempt.score += 1
        attempt.save()

    return Response({"is_correct": is_correct})



@api_view(['POST'])
def finish_quiz(request):
    attempt_id = request.data.get('attempt_id')
    attempt = get_object_or_404(QuizAttempt, id=attempt_id)

    attempt.completed = True
    attempt.save()

    accuracy = int((attempt.score / attempt.total_questions) * 100)

    return Response({
        "score": attempt.score,
        "total_questions": attempt.total_questions,
        "accuracy": accuracy
    })



@api_view(['GET'])
def review_answers(request, attempt_id):
    answers = QuizAnswer.objects.filter(attempt_id=attempt_id)
    serializer = QuizAnswerReviewSerializer(answers, many=True)
    return Response(serializer.data)


from django.contrib.auth import authenticate
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .serializers import AdminLoginSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

@api_view(['POST'])
@permission_classes([AllowAny])
def admin_login(request):
    serializer = AdminLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response(
            {"error": "Invalid email or password"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if not user.check_password(password):
        return Response(
            {"error": "Invalid email or password"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # 🔥 IMPORTANT ADMIN CHECK
    if not user.is_staff:
        return Response(
            {"error": "Not an admin user"},
            status=status.HTTP_403_FORBIDDEN
        )
    LoginActivity.objects.create(
        user=user,
        role="admin"
    )    

    # 🔐 GENERATE JWT TOKENS
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)

    return Response({
        "message": "Admin login successful",
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "admin": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": "Admin",
            "is_superuser": user.is_superuser
        },
        "user": {  # Add user object for SessionManager compatibility
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": "Admin"
        }
    })


from rest_framework.decorators import api_view
from .models import TrafficFine
from .serializers import TrafficFineSerializer


@api_view(['GET'])
def admin_traffic_fine_list(request):
    fines = TrafficFine.objects.all().order_by('id')
    serializer = TrafficFineSerializer(fines, many=True)
    return Response(serializer.data)


# ===== ADMIN: Traffic Fine Detail =====
@api_view(['GET'])
def admin_traffic_fine_detail(request, fine_id):
    fine = get_object_or_404(TrafficFine, id=fine_id)
    serializer = TrafficFineSerializer(fine)
    return Response(serializer.data)

@api_view(['POST'])
def admin_add_traffic_fine(request):
    serializer = TrafficFineSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message": "Traffic fine added successfully"},
            status=201
        )
    return Response(serializer.errors, status=400)

@api_view(['POST'])
def admin_delete_traffic_fine(request, fine_id):
    fine = get_object_or_404(TrafficFine, id=fine_id)
    fine.delete()
    return Response({"message": "Traffic fine deleted successfully"})


from rest_framework.decorators import api_view
from django.contrib.auth import get_user_model
from rest_framework.response import Response

User = get_user_model()

# =========================
# ADMIN: USER LIST
# =========================
@api_view(['GET'])
def admin_user_list(request):
    users = User.objects.all().order_by('id')
    data = []

    for user in users:
        data.append({
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": "Admin" if user.is_staff else "User"
        })

    return Response(data)


# =========================
# ADMIN: UPDATE USER
# =========================
@api_view(['PATCH', 'POST'])
def admin_update_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    # ✅ PARTIAL UPDATE
    if 'full_name' in request.data:
        user.full_name = request.data['full_name']
        
    if 'email' in request.data:
        user.email = request.data['email']

    if 'role' in request.data:
        role = request.data['role'].lower()
        if role == "admin":
            user.is_staff = True
            user.is_superuser = False
        else:
            user.is_staff = False
            user.is_superuser = False

    user.save()
    return Response({"message": "User updated successfully"})

# =========================
# ADMIN: ADD USER
# =========================
@api_view(['POST'])
def admin_add_user(request):
    email = request.data.get('email')
    password = request.data.get('password')
    full_name = request.data.get('full_name')
    role = request.data.get('role')

    if not email or not password:
        return Response({"error": "Email and password required"}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({"error": "Email already exists"}, status=400)

    user = User.objects.create_user(
        email=email,
        password=password,
        full_name=full_name
    )

    if role and role.lower() == "admin":
        user.is_staff = True
        user.is_superuser = False  # 👈 important

    user.save()
    return Response({"message": "User created successfully"}, status=201)


# =========================
# ADMIN: DELETE USER
# =========================
@api_view(['DELETE', 'POST'])
@permission_classes([IsAdminUser])
def admin_delete_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)

        if user.is_superuser:
            return Response(
                {"error": "Cannot delete superuser"},
                status=403
            )

        user.delete()
        return Response({"message": "User deleted"})

    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)


from .models import LoginActivity
from .serializers import LoginActivitySerializer

@api_view(['GET'])
def admin_login_activity(request):
    activities = LoginActivity.objects.all().order_by('-login_time')
    serializer = LoginActivitySerializer(activities, many=True)
    return Response(serializer.data)



from .models import QuizAttempt
from .serializers import AdminQuizResultSerializer

@api_view(['GET'])
def admin_quiz_results(request):
    attempts = QuizAttempt.objects.filter(
        completed=True
    ).order_by('-created_at')

    serializer = AdminQuizResultSerializer(attempts, many=True)
    return Response(serializer.data)


@api_view(['PATCH'])
def admin_update_traffic_fine(request, fine_id):
    try:
        fine = TrafficFine.objects.get(id=fine_id)
    except TrafficFine.DoesNotExist:
        return Response({"error": "Fine not found"}, status=404)

    if 'violation_name' in request.data:
        fine.violation_name = request.data['violation_name']

    if 'fine_amount' in request.data:
        fine.fine_amount = request.data['fine_amount']

    if 'legal_reference' in request.data:
        fine.legal_reference = request.data['legal_reference']

    if 'additional_penalty' in request.data:
        fine.additional_penalty = request.data['additional_penalty']

    fine.save()
    return Response({"message": "Traffic fine updated successfully"})


@api_view(['PATCH'])
def admin_update_quiz_question(request, question_id):
    try:
        q = QuizQuestion.objects.get(id=question_id)
    except QuizQuestion.DoesNotExist:
        return Response({"error": "Question not found"}, status=404)

    for field in [
        'question_text', 'option1', 'option2',
        'option3', 'option4', 'correct_option', 'explanation'
    ]:
        if field in request.data:
            setattr(q, field, request.data[field])

    q.save()
    return Response({"message": "Quiz question updated"})


@api_view(['PATCH'])
def admin_update_traffic_sign(request, sign_id):
    try:
        sign = TrafficSign.objects.get(id=sign_id)
    except TrafficSign.DoesNotExist:
        return Response({"error": "Sign not found"}, status=404)

    for field in ['title', 'category', 'shape', 'color', 'meaning']:
        if field in request.data:
            setattr(sign, field, request.data[field])

    sign.save()
    return Response({"message": "Traffic sign updated"})


from .serializers import AdminDetectionSerializer
from .models import DetectionHistory
from .serializers import DetectionHistorySerializer


def fake_ai_detect(image):
    return {
        "sign_name": "No Parking",
        "category": "regulatory",
        "confidence": 0.92,  # Use 0-1 range
        "meaning": "Parking is prohibited in this area"
    }


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def detect_sign(request):

    image = request.FILES.get('image')
    if not image:
        return Response(
            {"error": "Image is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    ai_result = fake_ai_detect(image)

    # Save user if authenticated, otherwise None for guest
    user = request.user if request.user and request.user.is_authenticated else None

    detection = DetectionHistory.objects.create(
        user=user,
        image=image,
        sign_name=ai_result['sign_name'],
        category=ai_result['category'],
        confidence=ai_result['confidence'],
        meaning=ai_result['meaning']
    )

    serializer = DetectionHistorySerializer(
        detection,
        context={'request': request}
    )

    return Response({
        "message": "Traffic sign detected successfully",
        "result": serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_detection_history(request):

    detections = DetectionHistory.objects.filter(
        user=request.user
    ).order_by('-detected_at')

    serializer = DetectionHistorySerializer(
        detections,
        many=True,
        context={'request': request}
    )

    return Response(serializer.data)


@api_view(['GET', 'POST'])
def user_detection_history(request, user_id=None):
    """Return detection history.

    - GET: if authenticated, returns user's detections; otherwise returns guest detections.
    - POST: accept JSON `{email, password}` to authenticate and return that user's detections.
    If `user_id` is provided (URL param) filter to that user's detections.
    """

    # Authenticate using posted credentials (optional)
    user_obj = None
    if request.method == 'POST':
        email = request.data.get('email')
        password = request.data.get('password')
        if not email or not password:
            return Response({"error": "email and password are required"}, status=400)

        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "Invalid credentials"}, status=401)

        if not user_obj.check_password(password):
            return Response({"error": "Invalid credentials"}, status=401)

    # Determine queryset based on authenticated user (from request or POST)
    if user_id is not None:
        qs = DetectionHistory.objects.filter(user_id=user_id)
    elif user_obj is not None:
        qs = DetectionHistory.objects.filter(user=user_obj)
    elif request.user and request.user.is_authenticated:
        qs = DetectionHistory.objects.filter(user=request.user)
    else:
        qs = DetectionHistory.objects.filter(user__isnull=True)

    qs = qs.order_by('-detected_at')

    serializer = DetectionHistorySerializer(qs, many=True, context={'request': request})
    return Response(serializer.data)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_detection(request, detection_id):
    try:
        try:
            detection = DetectionHistory.objects.get(
                id=detection_id,
                user=request.user
            )
        except DetectionHistory.DoesNotExist:
            return Response(
                {"error": "Detection not found"},
                status=404
            )

        detection.delete()

        return Response({
            "message": "Detection deleted successfully"
        })
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=500
        )

@api_view(['GET'])
def detection_stats(request):

    qs = DetectionHistory.objects.filter(user__isnull=True)

    return Response({
        "total": qs.count(),
        "warning": qs.filter(category='warning').count(),
        "regulatory": qs.filter(category='regulatory').count(),
        "informational": qs.filter(category='informational').count(),
    })



from .models import DetectionHistory
from .serializers import AdminDetectionSerializer


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_detection_list(request):
    """
    GET /api/admin/detections/
    GET /api/admin/detections/?user_id=3
    """

    user_id = request.GET.get('user_id')

    detections = DetectionHistory.objects.select_related('user')

    if user_id:
        detections = detections.filter(user_id=user_id)

    detections = detections.order_by('-detected_at')

    serializer = AdminDetectionSerializer(
        detections,
        many=True,
        context={'request': request}
    )
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_detection_detail(request, detection_id):
    detection = DetectionHistory.objects.select_related('user').get(id=detection_id)

    serializer = AdminDetectionSerializer(
        detection,
        context={'request': request}
    )
    return Response(serializer.data)

@api_view(['DELETE', 'POST'])
@permission_classes([IsAdminUser])
def admin_delete_detection(request, detection_id):
    try:
        detection = DetectionHistory.objects.get(id=detection_id)
        detection.delete()
        return Response({"message": "Detection deleted successfully"}, status=status.HTTP_200_OK)
    except DetectionHistory.DoesNotExist:
        return Response({"error": "Detection not found"}, status=status.HTTP_404_NOT_FOUND)




import os
import numpy as np
from django.http import JsonResponse
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from .models import DetectionHistory
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.shortcuts import render
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "detection", "model", "traffic_sign_classifier.keras")

# Get class names in same order as training
train_dir = os.path.join(BASE_DIR, "datasets", "classification", "train")
CLASS_NAMES = sorted([
    d for d in os.listdir(train_dir)
    if os.path.isdir(os.path.join(train_dir, d))
]) if os.path.exists(train_dir) else []

CONFIDENCE_THRESHOLD = 0.5  # 50% threshold to reject non-sign images

_model = None

def get_model():
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
                # Model not found - will use fake detection
                return None
        _model = load_model(MODEL_PATH)
    return _model


def index(request):
    """Render prediction upload page"""
    return render(request, 'detection/index.html', {'classes': CLASS_NAMES})



import os
import numpy as np
from django.conf import settings
from django.http import JsonResponse
from tensorflow.keras.preprocessing import image




from .models import DetectionHistory
          # list of class names




@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def detect_sign(request):
    try:
        # 1️⃣ IMAGE CHECK
        if 'image' not in request.FILES:
            return JsonResponse(
                {"success": False, "error": "Image not provided"},
                status=400
            )

        user = request.user   # 🔐 from JWT token
        img_file = request.FILES['image']

        # 2️⃣ SAVE IMAGE TO MEDIA/detections/
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'detections')
        os.makedirs(upload_dir, exist_ok=True)

        img_path = os.path.join(upload_dir, img_file.name)

        with open(img_path, 'wb+') as f:
            for chunk in img_file.chunks():
                f.write(chunk)

        # 3️⃣ LOAD MODEL
        model = get_model()

        # ==================================================
        # 🔹 FAKE AI (MODEL NOT FOUND)
        # ==================================================
        if model is None:
            ai = fake_ai_detect(img_file)

            history = DetectionHistory.objects.create(
                user=user,
                sign_name=ai['sign_name'],
                category=ai['category'],
                confidence=ai['confidence'],
                meaning=ai['meaning'],
                image=f"detections/{img_file.name}"
            )

            return JsonResponse({
                "success": True,
                "id": history.id,
                "sign_name": history.sign_name,
                "category": history.category,
                "confidence": history.confidence,
                "meaning": history.meaning,
                "image": request.build_absolute_uri(history.image.url)
            }, status=201)

        # ==================================================
        # 🔹 REAL AI MODEL
        # ==================================================
        img = image.load_img(img_path, target_size=(224, 224))
        img_array = image.img_to_array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        preds = model.predict(img_array, verbose=0)
        class_index = int(np.argmax(preds[0]))
        confidence = float(np.max(preds[0]))

        sign_name = CLASS_NAMES[class_index]

        # Dictionary for Sign Info (Folder Name -> {Category, Meaning, Display Name})
        # Keys MUST match folder names from dataset/train
        SIGN_INFO = {
            "all moto vehicle prohibited": {"category": "Regulatory", "meaning": "No motor vehicles allowed"},
            "axle load limit": {"category": "Regulatory", "meaning": "Axle load limit in effect"},
            "compulsary ahead": {"category": "Regulatory", "meaning": "Compulsory ahead only"},
            "compulsary keep left": {"category": "Regulatory", "meaning": "Keep left"},
            "compulsary turn left ahead": {"category": "Regulatory", "meaning": "Turn left ahead"},
            "compulsary turn right ahead": {"category": "Regulatory", "meaning": "Turn right ahead"},
            "cross road": {"category": "Warning", "meaning": "Crossroads ahead"},
            "dangerous dip": {"category": "Warning", "meaning": "Dangerous dip in road"},
            "falling rocks": {"category": "Warning", "meaning": "Risk of falling rocks"},
            "gap in median": {"category": "Warning", "meaning": "Gap in median ahead"},
            "give way": {"category": "Regulatory", "meaning": "Give way to other traffic"},
            "guarded level crossing": {"category": "Warning", "meaning": "Guarded railway crossing ahead"},
            "height limit": {"category": "Regulatory", "meaning": "Height restriction ahead"},
            "horn prohibited": {"category": "Regulatory", "meaning": "Use of horn prohibited"},
            "hospital ahead": {"category": "Informational", "meaning": "Hospital nearby"},
            "hump or rough road": {"category": "Warning", "meaning": "Speed hump or rough road"},
            "left hand curve": {"category": "Warning", "meaning": "Curve to the left"},
            "left reverse bend": {"category": "Warning", "meaning": "Double bend, first to left"},
            "left turn prohibited": {"category": "Regulatory", "meaning": "No left turn"},
            "loose gravel": {"category": "Warning", "meaning": "Loose gravel on road"},
            "men at work": {"category": "Warning", "meaning": "Road works ahead"},
            "narrow bridge": {"category": "Warning", "meaning": "Narrow bridge ahead"},
            "narrow road ahead": {"category": "Warning", "meaning": "Road narrows ahead"},
            "no entry": {"category": "Regulatory", "meaning": "No entry for vehicular traffic"},
            "no parking": {"category": "Regulatory", "meaning": "No parking"},
            "no stopping or standing": {"category": "Regulatory", "meaning": "No stopping or standing"},
            "overtaking prohibited": {"category": "Regulatory", "meaning": "No overtaking"},
            "pass either side": {"category": "Regulatory", "meaning": "Pass on either side"},
            "pedestrian crossing": {"category": "Warning", "meaning": "Pedestrian crossing ahead"},
            "petrol pump": {"category": "Informational", "meaning": "Petrol station ahead"},
            "quay side or river bank": {"category": "Warning", "meaning": "Unprotected quay or river bank"},
            "restriction ends": {"category": "Regulatory", "meaning": "End of all restrictions"},
            "right hand curve": {"category": "Warning", "meaning": "Curve to the right"},
            "right reverse bend": {"category": "Warning", "meaning": "Double bend, first to right"},
            "right turn prohibited": {"category": "Regulatory", "meaning": "No right turn"},
            "road widens ahead": {"category": "Warning", "meaning": "Road widens ahead"},
            "roundabout": {"category": "Regulatory", "meaning": "Roundabout ahead"},
            "school ahead": {"category": "Warning", "meaning": "School zone ahead"},
            "side road left": {"category": "Warning", "meaning": "Side road approaching from left"},
            "side road right": {"category": "Warning", "meaning": "Side road approaching from right"},
            "slippery road": {"category": "Warning", "meaning": "Road surface is slippery"},
            "speed limit 100": {"category": "Regulatory", "meaning": "Speed limit 100 km/h"},
            "speed limit 30": {"category": "Regulatory", "meaning": "Speed limit 30 km/h"},
            "speed limit 50": {"category": "Regulatory", "meaning": "Speed limit 50 km/h"},
            "staggered intersection": {"category": "Warning", "meaning": "Staggered junction ahead"},
            "steep ascent": {"category": "Warning", "meaning": "Steep hill upwards"},
            "steep descent": {"category": "Warning", "meaning": "Steep hill downwards"},
            "stop": {"category": "Regulatory", "meaning": "Stop and give way"},
            "straight prohibited": {"category": "Regulatory", "meaning": "No entry for straight traffic"},
            "t intersection": {"category": "Warning", "meaning": "T-intersection ahead"},
            "u turn": {"category": "Regulatory", "meaning": "U-turn allowed"},
            "u turn prohibited": {"category": "Regulatory", "meaning": "No U-turn"},
            "unguarded level crossing": {"category": "Warning", "meaning": "Unguarded railway crossing"},
            "width limit": {"category": "Regulatory", "meaning": "Width restriction"},
            "y intersection": {"category": "Warning", "meaning": "Y-intersection ahead"}
        }

        # Format the predicted name to be query-friendly (lowercase if needed, but keys are lowercase)
        # Assuming CLASS_NAMES comes from os.listdir which are lowercase based on 'dir' output
        
        info = SIGN_INFO.get(sign_name, {"category": "Informational", "meaning": "Traffic sign detected"})
        category = info["category"]
        meaning = info["meaning"]
        
        # Optionally beautify the sign name (Use Title Case if not explicitly formatted in dict)
        display_name = sign_name.title() if sign_name else "Unknown Sign"
        if "Speed Limit" in display_name:
             display_name = display_name.replace("Speed Limit", "Speed Limit ") # Ensure spacing if needed
        # Or better: use the key to format? No, let's just title case it.
        # "speed limit 30" -> "Speed Limit 30"


        if confidence < CONFIDENCE_THRESHOLD:
            return JsonResponse({
                "success": False,
                "error": "No traffic sign detected. Please upload a clear image of a traffic sign."
            }, status=400)
 
        history = DetectionHistory.objects.create(
            user=user,
            sign_name=display_name,
            category=category,
            confidence=confidence,
            meaning=meaning,
            image=f"detections/{img_file.name}"
        )

        return JsonResponse({
            "success": True,
            "id": history.id,
            "sign_name": history.sign_name,
            "category": history.category,
            "confidence": history.confidence,
            "meaning": history.meaning,
            "image": request.build_absolute_uri(history.image.url)
        }, status=201)

    except Exception as e:
        return JsonResponse(
            {"success": False, "error": str(e)},
            status=500
        )



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detection_history(request):
    qs = DetectionHistory.objects.filter(user=request.user)
    serializer = DetectionHistorySerializer(qs, many=True)
    return Response(serializer.data)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detection_stats(request):
    qs = DetectionHistory.objects.filter(user=request.user)

    return JsonResponse({
        "total": qs.count(),
        "warning": qs.filter(category='warning').count(),
        "regulatory": qs.filter(category='regulatory').count(),
        "informational": qs.filter(category='informational').count(),
    })



@require_http_methods(["GET"])
def model_info(request):
    """API endpoint for model information"""
    try:
        model = get_model()
        return JsonResponse({
            "success": True,
            "model_type": "MobileNetV2 with Transfer Learning",
            "input_shape": (224, 224, 3),
            "output_classes": len(CLASS_NAMES),
            "total_classes": CLASS_NAMES,
            "model_path": MODEL_PATH,
            "classes_count": len(CLASS_NAMES)
        })
    except Exception as e:
        return JsonResponse({"error": str(e), "success": False}, status=500)


@require_http_methods(["GET"])
def class_list(request):
    """API endpoint to get list of all traffic sign classes"""
    return JsonResponse({
        "success": True,
        "classes": CLASS_NAMES,
        "total_classes": len(CLASS_NAMES)
    })

class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if not email or not new_password or not confirm_password:
            return Response({"error": "All fields are required"}, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response({"error": "Passwords do not match"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email=email)
            user.set_password(new_password)
            user.save()
            return Response({"message": "Password reset successful"}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "User with this email does not exist"}, status=status.HTTP_404_NOT_FOUND)
