from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Avg, Count, Q
from datetime import timedelta
import json

from .models import Farm, SensorNode, SensorReading, Alert
from .serializers import (
    FarmSerializer, SensorNodeSerializer, SensorReadingSerializer,
    SensorReadingCreateSerializer, AlertSerializer
)

class FarmViewSet(viewsets.ModelViewSet):
    serializer_class = FarmSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Farm.objects.filter(owner=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class SensorNodeViewSet(viewsets.ModelViewSet):
    serializer_class = SensorNodeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SensorNode.objects.filter(farm__owner=self.request.user)
    
    @action(detail=True, methods=['get'])
    def recent_readings(self, request, pk=None):
        sensor = self.get_object()
        readings = sensor.readings.all()[:50]  # Last 50 readings
        serializer = SensorReadingSerializer(readings, many=True)
        return Response(serializer.data)

class SensorReadingViewSet(viewsets.ModelViewSet):
    serializer_class = SensorReadingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SensorReading.objects.filter(sensor__farm__owner=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return SensorReadingCreateSerializer
        return SensorReadingSerializer

class AlertViewSet(viewsets.ModelViewSet):
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Alert.objects.filter(farm__owner=self.request.user)
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        alert.is_resolved = True
        alert.resolved_at = timezone.now()
        alert.save()
        return Response({'status': 'Alert resolved'})

# API endpoint for simulated sensor data ingestion
@api_view(['POST'])
@permission_classes([AllowAny])  # For sensor simulation - in production, use proper authentication
def sensor_data_ingestion(request):
    """
    Endpoint for receiving sensor data from simulated IoT devices
    Expected JSON format:
    {
        "node_id": "TEMP_001",
        "value": 25.5,
        "unit": "°C",
        "battery_level": 95,
        "signal_strength": -45
    }
    """
    try:
        serializer = SensorReadingCreateSerializer(data=request.data)
        if serializer.is_valid():
            reading = serializer.save()
            
            # Check for alerts based on sensor readings
            check_and_create_alerts(reading)
            
            return Response({
                'status': 'success',
                'message': 'Sensor data received successfully',
                'reading_id': reading.id
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'status': 'error',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
    
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def check_and_create_alerts(reading):
    """Create alerts based on sensor readings"""
    sensor = reading.sensor
    value = reading.value
    
    # Define thresholds for different sensor types
    alert_conditions = {
        'temperature': {'min': 15, 'max': 35, 'unit': '°C'},
        'humidity': {'min': 40, 'max': 80, 'unit': '%'},
        'soil_moisture': {'min': 30, 'max': 70, 'unit': '%'},
        'ph_level': {'min': 6.0, 'max': 7.5, 'unit': 'pH'},
        'light_intensity': {'min': 200, 'max': 800, 'unit': 'lux'},
        'co2_level': {'min': 300, 'max': 1000, 'unit': 'ppm'},
    }
    
    if sensor.sensor_type in alert_conditions:
        thresholds = alert_conditions[sensor.sensor_type]
        
        if value < thresholds['min']:
            Alert.objects.create(
                farm=sensor.farm,
                sensor=sensor,
                message=f"Low {sensor.sensor_type}: {value}{thresholds['unit']} (below {thresholds['min']}{thresholds['unit']})",
                severity='medium'
            )
        elif value > thresholds['max']:
            Alert.objects.create(
                farm=sensor.farm,
                sensor=sensor,
                message=f"High {sensor.sensor_type}: {value}{thresholds['unit']} (above {thresholds['max']}{thresholds['unit']})",
                severity='high'
            )
    
    # Battery level alert
    if reading.battery_level < 20:
        Alert.objects.create(
            farm=sensor.farm,
            sensor=sensor,
            message=f"Low battery warning for {sensor.node_id}: {reading.battery_level}%",
            severity='medium'
        )

# Dashboard view
def dashboard(request):
    """Render the main dashboard"""
    return render(request, 'dashboard.html')

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """API endpoint for dashboard statistics"""
    user_farms = Farm.objects.filter(owner=request.user)
    

    # Get recent readings (last 24 hours)
    recent_time = timezone.now() - timedelta(hours=24)
    recent_readings = SensorReading.objects.filter(
        sensor__farm__owner=request.user,
        timestamp__gte=recent_time
    )
    
    # Calculate statistics
    stats = {
        'total_farms': user_farms.count(),
        'active_sensors': SensorNode.objects.filter(
            farm__owner=request.user, 
            is_active=True
        ).count(),
        'recent_readings': recent_readings.count(),
        'unresolved_alerts': Alert.objects.filter(
            farm__owner=request.user,
            is_resolved=False
        ).count(),
    }
    
    # Get sensor averages by type for the last 24 hours
    sensor_averages = {}
    for sensor_type, _ in SensorNode.SENSOR_TYPES:
        avg_value = recent_readings.filter(
            sensor__sensor_type=sensor_type
        ).aggregate(avg_value=Avg('value'))['avg_value']
        
        if avg_value is not None:
            sensor_averages[sensor_type] = round(avg_value, 2)
    
    stats['sensor_averages'] = sensor_averages
    
    return Response(stats)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def sensor_chart_data(request):
    """API endpoint for chart data"""
    sensor_type = request.GET.get('sensor_type', 'temperature')
    hours = int(request.GET.get('hours', 24))
    
    time_threshold = timezone.now() - timedelta(hours=hours)
    
    readings = SensorReading.objects.filter(
        sensor__farm__owner=request.user,
        sensor__sensor_type=sensor_type,
        timestamp__gte=time_threshold
    ).order_by('timestamp')
    
    chart_data = []
    for reading in readings:
        chart_data.append({
            'timestamp': reading.timestamp.isoformat(),
            'value': reading.value,
            'sensor_id': reading.sensor.node_id,
            'farm_name': reading.sensor.farm.name
        })
    
    return Response(chart_data)