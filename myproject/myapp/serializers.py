from rest_framework import serializers
from .models import User

class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['full_name', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data['full_name']
        )
        return user


def validate_email(self, value):
    if User.objects.filter(email=value).exists():
        raise serializers.ValidationError("Email already registered")
    return value


from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password")

        if not user.check_password(password):
            raise serializers.ValidationError("Invalid email or password")

        if not user.is_active:
            raise serializers.ValidationError("User is inactive")

        data['user'] = user
        return data


from rest_framework import serializers
from .models import TrafficFine


class TrafficFineSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrafficFine
        fields = '__all__'


from rest_framework import serializers
from .models import TrafficSign

class TrafficSignSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrafficSign
        fields = '__all__'




from rest_framework import serializers
from .models import TrafficSign

class TrafficSignSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = TrafficSign
        fields = [
            'id',
            'title',
            'image',
            'category',
            'shape',
            'color',
            'meaning'
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None



from rest_framework import serializers
from .models import QuizQuestion, QuizAnswer


class QuizQuestionSerializer(serializers.ModelSerializer):
    options = serializers.SerializerMethodField()

    class Meta:
        model = QuizQuestion
        fields = ['id', 'question_text', 'options', 'category']

    def get_options(self, obj):
        return [
            obj.option1,
            obj.option2,
            obj.option3,
            obj.option4
        ]


class QuizAnswerReviewSerializer(serializers.ModelSerializer):
    question = serializers.CharField(source='question.question_text')
    your_answer = serializers.SerializerMethodField()
    correct_answer = serializers.SerializerMethodField()
    explanation = serializers.CharField(source='question.explanation')

    class Meta:
        model = QuizAnswer
        fields = [
            'question',
            'your_answer',
            'correct_answer',
            'is_correct',
            'explanation'
        ]

    def get_your_answer(self, obj):
        return getattr(obj.question, f'option{obj.selected_option}')

    def get_correct_answer(self, obj):
        return getattr(obj.question, f'option{obj.question.correct_option}')
    


from rest_framework import serializers

class AdminLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()




from .models import LoginActivity

class LoginActivitySerializer(serializers.ModelSerializer):
    email = serializers.CharField(source='user.email')

    class Meta:
        model = LoginActivity
        fields = ['id', 'email', 'role', 'login_time']


from .models import QuizAttempt

class AdminQuizResultSerializer(serializers.ModelSerializer):
    email = serializers.CharField(source='user.email', default="Guest")
    date = serializers.DateTimeField(source='created_at', format="%Y-%m-%d")
    score_text = serializers.SerializerMethodField()

    class Meta:
        model = QuizAttempt
        fields = [
            'id',
            'email',
            'date',
            'score_text'
        ]

    def get_score_text(self, obj):
        return f"{obj.score} / {obj.total_questions}"


from rest_framework import serializers
from .models import DetectionHistory

class DetectionHistorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = DetectionHistory
        fields = [
            'id',
            'image',
            'sign_name',
            'category',
            'confidence',
            'meaning',
            'detected_at'
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return None

from rest_framework import serializers
from .models import DetectionHistory

class AdminDetectionSerializer(serializers.ModelSerializer):
    user_email = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = DetectionHistory
        fields = [
            'id',
            'user_email',
            'sign_name',
            'category',
            'confidence',
            'meaning',
            'image',
            'detected_at'
        ]

    def get_user_email(self, obj):
        if obj.user:
            return obj.user.email
        return "Guest User"

    def get_image(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return None
