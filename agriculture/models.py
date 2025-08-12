from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Farm(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    area_hectares = models.FloatField(validators=[MinValueValidator(0.1)])
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.location}"

    class Meta:
        ordering = ['name']

class SensorNode(models.Model):
    SENSOR_TYPES = [
        ('temperature', 'Temperature'),
        ('humidity', 'Humidity'),
        ('soil_moisture', 'Soil Moisture'),
        ('ph_level', 'pH Level'),
        ('light_intensity', 'Light Intensity'),
        ('co2_level', 'CO2 Level'),
    ]

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='sensors')
    sensor_type = models.CharField(max_length=20, choices=SENSOR_TYPES)
    node_id = models.CharField(max_length=50, unique=True)
    location_description = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    last_maintenance = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.farm.name} - {self.sensor_type} ({self.node_id})"

    class Meta:
        ordering = ['farm', 'sensor_type']

class SensorReading(models.Model):
    sensor = models.ForeignKey(SensorNode, on_delete=models.CASCADE, related_name='readings')
    value = models.FloatField()
    unit = models.CharField(max_length=20)
    timestamp = models.DateTimeField(auto_now_add=True)
    battery_level = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        default=100
    )
    signal_strength = models.IntegerField(
        validators=[MinValueValidator(-100), MaxValueValidator(0)],
        default=-50
    )

    def __str__(self):
        return f"{self.sensor.sensor_type}: {self.value}{self.unit} at {self.timestamp}"

    class Meta:
        ordering = ['-timestamp']

class Alert(models.Model):
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='alerts')
    sensor = models.ForeignKey(SensorNode, on_delete=models.CASCADE, null=True, blank=True)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.farm.name} - {self.severity}: {self.message[:50]}..."

    class Meta:
        ordering = ['-created_at']