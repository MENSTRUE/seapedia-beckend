from django.urls import path
from . import views
urlpatterns = [
    path('jobs/', views.AvailableJobsView.as_view()),
    path('jobs/<int:job_id>/take/', views.TakeJobView.as_view()),
    path('jobs/<int:job_id>/complete/', views.CompleteJobView.as_view()),
    path('history/', views.DriverJobHistoryView.as_view()),
    path('earnings/', views.DriverEarningsView.as_view()),
]
