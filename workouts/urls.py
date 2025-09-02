from django.urls import path
from . import views

app_name = 'workouts'

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path('process/', views.process_message, name='process_message'),
    path('list/', views.workout_list, name='workout_list'),
    path('analysis/<str:exercise_name>/', views.exercise_analysis, name='exercise_analysis'),
]
