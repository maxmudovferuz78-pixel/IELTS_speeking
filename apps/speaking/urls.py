from django.urls import path
from . import views

app_name = 'speaking'

urlpatterns = [
    path('', views.SpeakingHomeView.as_view(), name='home'),
    path('processing/<int:pk>/', views.ProcessingView.as_view(), name='processing'),
    path('status/<int:pk>/', views.SessionStatusView.as_view(), name='status'),
    path('result/<int:pk>/', views.ResultView.as_view(), name='result'),
    path('history/', views.HistoryView.as_view(), name='history'),
]