from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from django.contrib.auth.models import BaseUserManager

from django.contrib.auth.models import BaseUserManager

class UserManager(BaseUserManager):

    def create_user(self, email, password=None, full_name=None):
        if not email:
            raise ValueError("Email is required")

        if not full_name:
            full_name = "User"

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            full_name=full_name
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, full_name="Admin"):
        user = self.create_user(
            email=email,
            password=password,
            full_name=full_name
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=100)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # IMPORTANT

    def __str__(self):
        return self.email



from django.db import models

class TrafficFine(models.Model):
    violation_name = models.CharField(max_length=255)
    description = models.TextField()
    fine_amount = models.IntegerField()
    legal_reference = models.CharField(max_length=255)
    additional_penalty = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.violation_name


from django.db import models
from django.conf import settings

class QuizQuestion(models.Model):
    question_text = models.CharField(max_length=255)

    option1 = models.CharField(max_length=100)
    option2 = models.CharField(max_length=100)
    option3 = models.CharField(max_length=100)
    option4 = models.CharField(max_length=100)

    correct_option = models.IntegerField()  # 1 to 4
    category = models.CharField(max_length=50)
    explanation = models.TextField()

    def __str__(self):
        return self.question_text


class QuizAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    score = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=12)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)



class QuizAnswer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE)
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE)
    selected_option = models.IntegerField()
    is_correct = models.BooleanField()



from django.db import models

class TrafficSign(models.Model):

    CATEGORY_CHOICES = [
        ('regulatory', 'Regulatory'),
        ('warning', 'Warning'),
        ('informational', 'Informational'),
    ]

    SHAPE_CHOICES = [
        ('circle', 'Circle'),
        ('triangle', 'Triangle'),
        ('rectangle', 'Rectangle'),
        ('octagon', 'Octagon'),
        ('diamond', 'Diamond'),
    ]

    COLOR_CHOICES = [
        ('red', 'Red'),
        ('blue', 'Blue'),
        ('yellow', 'Yellow'),
        ('green', 'Green'),
        ('white', 'White'),
        ('black', 'Black'),
    ]

    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to='traffic_signs/')
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )
    shape = models.CharField(
        max_length=20,
        choices=SHAPE_CHOICES
    )
    color = models.CharField(
        max_length=20,
        choices=COLOR_CHOICES
    )
    meaning = models.TextField()

    def __str__(self):
        return self.title


from django.conf import settings
from django.db import models

class LoginActivity(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('user', 'User'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    login_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.role}"


from django.conf import settings
from django.db import models

class DetectionHistory(models.Model):

    CATEGORY_CHOICES = (
        ('warning', 'Warning'),
        ('regulatory', 'Regulatory'),
        ('informational', 'Informational'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='detections',
        null=True,
        blank=True
    )

    sign_name = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    confidence = models.FloatField()
    meaning = models.TextField(blank=True)
    image = models.ImageField(upload_to='detections/')
    detected_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        email = self.user.email if self.user else "Guest"
        return f"{email} - {self.sign_name}"



