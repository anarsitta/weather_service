from django.db import models


class WeatherQuery(models.Model):
    UNIT_CELSIUS = 'C'
    UNIT_FAHRENHEIT = 'F'
    UNIT_CHOICES = (
        (UNIT_CELSIUS, 'Celsius'),
        (UNIT_FAHRENHEIT, 'Fahrenheit'),
    )

    city = models.CharField(max_length=200, db_index=True)
    requested_at = models.DateTimeField(auto_now_add=True, db_index=True)
    unit = models.CharField(max_length=1, choices=UNIT_CHOICES, default=UNIT_CELSIUS)
    weather_data = models.JSONField()
    served_from_cache = models.BooleanField(default=False)
    client_ip = models.CharField(max_length=64, blank=True, default='', db_index=True)

    class Meta:
        ordering = ('-requested_at',)
        indexes = [
            models.Index(fields=['city', 'requested_at']),
            models.Index(fields=['client_ip', 'requested_at']),
        ]

    def __str__(self) -> str:
        return f'{self.city} [{self.unit}] @ {self.requested_at.isoformat()}'
