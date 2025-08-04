from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('', views.assignment_list, name='assignment_list'),
    path('add/', views.assignment_create, name='assignment_create'),
    path('<int:pk>/edit/', views.assignment_edit, name='assignment_edit'),
    path('<int:pk>/delete/', views.assignment_delete, name='assignment_delete'),
    path('<int:pk>/submit/', views.submit_assignment, name='submit_assignment'),
    path('my-submissions/', views.student_submissions, name='student_submissions'),
    path('teacher/submissions/', views.teacher_submissions, name='teacher_submissions'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),

]
