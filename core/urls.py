from django.contrib.auth.views import LogoutView
from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('lessons/', lessons_list, name='lessons'),
    path('lesson/<int:id>/', lesson_detail, name='lesson_detail'),
    path('profile/edit/', edit_profile, name='edit_profile'),
    path('practice/', practice, name='practice'),
    path('practice/<int:id>/', practice_detail, name='practice_detail'),
    path('run-code/<int:task_id>/', run_code_safe, name='run_code_safe'),
    path('check-code/<int:task_id>/', check_code, name='check_code'),
    path('login/', user_login, name="login"),
    path('profile/', profile, name='profile'),
    path('register/', register, name='register'),
]