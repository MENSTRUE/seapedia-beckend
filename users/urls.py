from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view()),
    path('login/', views.LoginView.as_view()),
    path('logout/', views.LogoutView.as_view()),
    path('profile/', views.ProfileView.as_view()),
    path('add-role/', views.AddRoleView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
]

from .admin_views import AdminDashboardView, AdminSimulateDayView
urlpatterns += [
    path('admin/dashboard/', AdminDashboardView.as_view()),
    path('admin/simulate-day/', AdminSimulateDayView.as_view()),
]
