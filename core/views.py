from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .forms import UserUpdateForm, ProfileUpdateForm
from django.contrib.auth import authenticate, login
from django.views.decorators.http import require_POST
from .models import *
import subprocess
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


FORBIDDEN_WORDS = [
    "import", "os", "sys", "subprocess",
    "open", "eval", "exec", "__"
]

def normalize_code(code: str) -> str:
    return code.lower().replace(" ", "")

@require_POST
def check_code(request, task_id):
    task = get_object_or_404(PracticeTask, id=task_id)
    raw_code = request.POST.get("code", "")
    code = normalize_code(raw_code)

    errors = []
    result_output = task.expected_output or ""

    if not raw_code.strip():
        return JsonResponse({
            "success": False,
            "errors": ["Поле с кодом пустое."]
        })

    if task.order == 1:
        if "name=" not in code:
            errors.append("Нужно создать переменную name.")
        if "print(" not in raw_code.lower():
            errors.append("Нужно использовать print().")
        if "привет" not in code:
            errors.append("В выводе должно быть слово 'Привет'.")

    elif task.order == 2:
        if "a=" not in code:
            errors.append("Нужно создать переменную a.")
        if "b=" not in code:
            errors.append("Нужно создать переменную b.")
        if "10" not in code:
            errors.append("Нужно использовать число 10.")
        if "5" not in code:
            errors.append("Нужно использовать число 5.")
        if "+" not in code:
            errors.append("Нет операции сложения.")
        if "print(" not in raw_code.lower():
            errors.append("Нужно вывести результат через print().")

    elif task.order == 3:
        if "age=" not in code:
            errors.append("Нужно создать переменную age.")
        if "if" not in code:
            errors.append("Нужно использовать if.")
        if "else" not in code:
            errors.append("Нужно использовать else.")
        if "print(" not in raw_code.lower():
            errors.append("Нужно вывести результат через print().")

    elif task.order == 4:
        if "for" not in code:
            errors.append("Нужно использовать цикл for.")
        if "print(" not in raw_code.lower():
            errors.append("Нужно вывести результат через print().")

    elif task.order == 5:
        if "[" not in code or "]" not in code:
            errors.append("Нужно создать список.")
        if "for" not in code:
            errors.append("Нужно использовать цикл for.")
        if "print(" not in raw_code.lower():
            errors.append("Нужно вывести результат через print().")

    elif task.order == 6:
        if "{" not in code or "}" not in code:
            errors.append("Нужно использовать словарь.")
        if "print(" not in raw_code.lower():
            errors.append("Нужно вывести данные через print().")

    elif task.order == 7:
        if "def" not in code:
            errors.append("Нужно создать функцию через def.")
        if "return" not in code:
            errors.append("Нужно использовать return.")

    elif task.order == 8:
        if "class" not in code:
            errors.append("Нужно создать класс.")
        if "__init__" not in code:
            errors.append("Нужно использовать __init__.")

    elif task.order == 9:
        if "for" not in code:
            errors.append("Нужно использовать цикл for.")
        if "if" not in code:
            errors.append("Нужно использовать if.")
        if "%" not in code:
            errors.append("Нужно использовать оператор % для проверки чётности.")

    else:
        errors.append("Для этой задачи пока не настроена проверка.")

    if errors:
        PracticeSubmission.objects.create(
            user=request.user,
            task=task,
            code=raw_code,
            is_correct=False,
            attempts=1
        )

        return JsonResponse({
            "success": False,
            "errors": errors
        })

    submission, created = PracticeSubmission.objects.get_or_create(
        user=request.user,
        task=task,
        defaults={
            "code": raw_code,
            "is_correct": True,
            "attempts": 1
        }
    )

    if not created:
        submission.code = raw_code
        submission.is_correct = True
        submission.save()

    return JsonResponse({
        "success": True,
        "output": result_output,
        "message": "Код выглядит правильно."
    })

@csrf_exempt
def run_code_safe(request, task_id):
    if request.method == "POST":
        code = request.POST.get("code", "")

        for word in FORBIDDEN_WORDS:
            if word in code:
                return JsonResponse({
                    "output": "Ошибка: запрещённая команда",
                    "is_correct": False
                })

        try:
            result = subprocess.run(
                ["python", "-c", code],
                capture_output=True,
                text=True,
                timeout=2
            )

            output = result.stdout.strip()
            error = result.stderr.strip()

            if error:
                return JsonResponse({
                    "output": error,
                    "is_correct": False
                })

            task = PracticeTask.objects.get(id=task_id)

            expected = task.expected_output.strip()

            if output == expected:
                return JsonResponse({
                    "output": output,
                    "is_correct": True,
                    "message": "✅ Правильно!"
                })
            else:
                return JsonResponse({
                    "output": output,
                    "is_correct": False,
                    "expected": expected,
                    "message": "❌ Неверный результат"
                })

        except Exception as e:
            return JsonResponse({
                "output": str(e),
                "is_correct": False
            })

def home(request):
    return render(request, 'index.html')

def lessons_list(request):
    lessons = Lesson.objects.all()

    completed_ids = []

    if request.user.is_authenticated:
        completed_ids = UserProgress.objects.filter(
            user=request.user,
            completed=True
        ).values_list('lesson_id', flat=True)

    context = {
        'lessons': lessons,
        'completed_ids': completed_ids,
    }

    return render(request, 'lessons.html', context)

@login_required
def lesson_detail(request, id):
    lesson = get_object_or_404(Lesson, id=id)
    next_lesson = Lesson.objects.filter(id__gt=lesson.id).order_by('id').first()

    progress, created = UserProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson
    )

    if not progress.completed:
        progress.completed = True
        progress.save()

    context = {
        'lesson': lesson,
        'is_completed': progress.completed,
        'next_lesson': next_lesson,
    }

    return render(request, 'lesson.html', context)

def practice(request):
    tasks = PracticeTask.objects.all()

    solved_tasks = []

    if request.user.is_authenticated:
        solved_tasks = PracticeSubmission.objects.filter(
            user=request.user,
            is_correct=True
        ).values_list('task_id', flat=True)

    return render(request, 'practic.html', {
        'tasks': tasks,
        'solved_tasks': solved_tasks
    })

@login_required
def practice_detail(request, id):
    task = get_object_or_404(PracticeTask, id=id)

    previous_task = PracticeTask.objects.filter(id__lt=task.id).order_by('-id').first()
    next_task = PracticeTask.objects.filter(id__gt=task.id).order_by('id').first()

    submission, created = PracticeSubmission.objects.get_or_create(
        user=request.user,
        task=task
    )

    if request.method == 'POST':
        submission.code = request.POST.get('code', '')
        submission.output = request.POST.get('output', '')
        submission.save()
        return redirect('practice_detail', id=task.id)

    context = {
        'task': task,
        'submission': submission,
        'previous_task': previous_task,
        'next_task': next_task,
    }

    return render(request, 'core/practice_detail.html', context)

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            return redirect('profile')
        
        else:

            return render(request, 'login.html', {'error': 'Неверный логин или пароль'})

    return render(request, 'login.html')

@login_required
def edit_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            return redirect('profile')  
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }

    return render(request, 'edit_profile.html', context)

@login_required
def profile(request):
    profile_obj, created = UserProfile.objects.get_or_create(user=request.user)
    avatar = request.user.userprofile.avatar_url

    completed_lessons = UserProgress.objects.filter(
        user=request.user,
        completed=True
    ).count()

    solved_count = 0
    total_tasks = PracticeTask.objects.count()

    if request.user.is_authenticated:
        solved_count = PracticeSubmission.objects.filter(
            user=request.user,
            is_correct=True
        ).count()

    context = {
        'solved_count': solved_count,
        'total_tasks': total_tasks,
        'profile': profile_obj,
        'avatar': avatar,
        'progress': {
            'lessons': completed_lessons,
            'tasks': profile_obj.tasks_completed,
            'level': profile_obj.level,
        }
    }

    return render(request, 'profile.html', context)


def register(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})