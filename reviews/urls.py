from django.urls import path
from . import views
urlpatterns = [
    path('', views.AppReviewListCreateView.as_view()),
]
