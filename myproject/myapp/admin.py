from django.contrib import admin
from .models import (
    TrafficFine,
    TrafficSign,
    QuizQuestion,
    QuizAttempt,
    QuizAnswer
)

# -----------------------------
# Traffic Fine Admin
# -----------------------------
@admin.register(TrafficFine)
class TrafficFineAdmin(admin.ModelAdmin):
    list_display = ('id', 'violation_name', 'fine_amount')
    search_fields = ('violation_name', 'legal_reference')


# -----------------------------
# Traffic Sign Admin
# -----------------------------
@admin.register(TrafficSign)
class TrafficSignAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'shape', 'color')
    list_filter = ('category', 'shape', 'color')
    search_fields = ('title', 'meaning')


# -----------------------------
# Quiz Question Admin
# -----------------------------
@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'question_text', 'category', 'correct_option')
    list_filter = ('category',)
    search_fields = ('question_text',)


# -----------------------------
# Quiz Attempt Admin
# -----------------------------
@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'score', 'total_questions', 'completed', 'created_at')
    list_filter = ('completed', 'created_at')
    readonly_fields = ('created_at',)


# -----------------------------
# Quiz Answer Admin
# -----------------------------
@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'attempt', 'question', 'selected_option', 'is_correct')
    list_filter = ('is_correct',)


from django.contrib import admin
from .models import LoginActivity

admin.site.register(LoginActivity)
