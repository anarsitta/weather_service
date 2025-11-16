from django.contrib import admin

from weather.models import WeatherQuery


@admin.register(WeatherQuery)
class WeatherQueryAdmin(admin.ModelAdmin):
    list_display = ('city', 'unit', 'requested_at', 'served_from_cache', 'client_ip')
    list_filter = ('unit', 'served_from_cache')
    search_fields = ('city', 'client_ip')
    ordering = ('-requested_at',)
