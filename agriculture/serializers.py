from rest_framework import serializers
from .models import Farm, SensorNode, SensorReading, Alert
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class FarmSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    sensor_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Farm
        fields = ['id', 'name', 'location', 'area_hectares', 'owner', 
                 'created_at', 'is_active', 'sensor_count']
    
    def get_sensor_count(self, obj):
        return obj.sensors.filter(is_active=True).count()

class SensorNodeSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source='farm.name', read_only=True)
    latest_reading = serializers.SerializerMethodField()
    
    class Meta:
        model = SensorNode
        fields = ['id', 'farm', 'farm_name', 'sensor_type', 'node_id',
                 'location_description', 'is_active', 'last_maintenance',
                 'created_at', 'latest_reading']
    
    def get_latest_reading(self, obj):
        latest = obj.readings.first()
        if latest:
            return {
                'value': latest.value,
                'unit': latest.unit,
                'timestamp': latest.timestamp,
                'battery_level': latest.battery_level
            }
        return None

class SensorReadingSerializer(serializers.ModelSerializer):
    sensor_info = serializers.SerializerMethodField()
    
    class Meta:
        model = SensorReading
        fields = ['id', 'sensor', 'sensor_info', 'value', 'unit', 
                 'timestamp', 'battery_level', 'signal_strength']
    
    def get_sensor_info(self, obj):
        return {
            'node_id': obj.sensor.node_id,
            'sensor_type': obj.sensor.sensor_type,
            'farm_name': obj.sensor.farm.name
        }

class SensorReadingCreateSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating readings from simulated sensors"""
    node_id = serializers.CharField(write_only=True)
    
    class Meta:
        model = SensorReading
        fields = ['node_id', 'value', 'unit', 'battery_level', 'signal_strength']
    
    def create(self, validated_data):
        node_id = validated_data.pop('node_id')
        try:
            sensor = SensorNode.objects.get(node_id=node_id, is_active=True)
            validated_data['sensor'] = sensor
            return super().create(validated_data)
        except SensorNode.DoesNotExist:
            raise serializers.ValidationError(f"Active sensor with node_id '{node_id}' not found")

class AlertSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source='farm.name', read_only=True)
    sensor_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Alert
        fields = ['id', 'farm', 'farm_name', 'sensor', 'sensor_info', 
                 'message', 'severity', 'is_resolved', 'created_at', 'resolved_at']
    
    def get_sensor_info(self, obj):
        if obj.sensor:
            return {
                'node_id': obj.sensor.node_id,
                'sensor_type': obj.sensor.sensor_type
            }
        return None