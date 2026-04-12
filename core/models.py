from django.db import models
from ckeditor.fields import RichTextField
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    lessons_completed = models.IntegerField(default=0)
    tasks_completed = models.IntegerField(default=0)
    level = models.CharField(max_length=20, default='Новичок')

    @property
    def avatar_url(self):
        try:
            if self.avatar and hasattr(self.avatar, 'url'):
                return self.avatar.url
        except:
            pass
        return '/static/images/default-avatar.png'

    def __str__(self):
        return self.user.username

class Lesson(models.Model):
    DIFFICULTY_CHOICES = [
        ('beginner', 'Новичок'),
        ('medium', 'Средний'),
        ('advanced', 'Продвинутый'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    content = RichTextField()
    code = models.TextField(blank=True, null=True)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)

    def __str__(self):
        return self.title
    
class PracticeTask(models.Model):
    DIFFICULTY_CHOICES = [
        ('beginner', 'Новичок'),
        ('medium', 'Средний'),
        ('advanced', 'Продвинутый'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()

    task = models.TextField(blank=True)  
    hint = models.TextField(blank=True)
    solution = models.TextField(blank=True)
    expected_output = models.TextField(blank=True)

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES
    )

    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title

class PracticeSubmission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    task = models.ForeignKey(PracticeTask, on_delete=models.CASCADE)

    code = models.TextField(blank=True)
    output = models.TextField(blank=True)

    is_correct = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.task.title}"

class UserProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)

    completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user} - {self.lesson}"