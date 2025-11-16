from django.urls import path
from weather.views import WeatherFetchView, WeatherHistoryView, WeatherHistoryExportView

urlpatterns = [
    path('fetch/', WeatherFetchView.as_view(), name='weather-fetch'),
    path('history/', WeatherHistoryView.as_view(), name='weather-history'),
    path('history/export/', WeatherHistoryExportView.as_view(), name='weather-history-export'),
]

