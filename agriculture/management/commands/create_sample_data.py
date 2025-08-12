from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random
from agriculture.models import Farm, SensorNode, SensorReading, Alert

class Command(BaseCommand):
    help = 'Create sample data for the Smart Agriculture dashboard'

    def handle(self, *args, **options):
        # Get or create admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user'))

        # Create sample farms
        farms_data = [
            {'name': 'Green Valley Farm', 'location': 'Eastern Province', 'area_hectares': 25.5},
            {'name': 'Sunset Meadows', 'location': 'Western Province', 'area_hectares': 18.2},
            {'name': 'Highland Ranch', 'location': 'Northern Province', 'area_hectares': 32.0},
        ]
        
        farms = []
        for farm_data in farms_data:
            farm, created = Farm.objects.get_or_create(
                name=farm_data['name'],
                defaults={
                    'location': farm_data['location'],
                    'area_hectares': farm_data['area_hectares'],
                    'owner': admin_user
                }
            )
            farms.append(farm)
            if created:
                self.stdout.write(f'Created farm: {farm.name}')

        # Create sample sensors
        sensor_types = ['temperature', 'humidity', 'soil_moisture', 'ph_level', 'light_intensity']
        sensors = []
        
        for i, farm in enumerate(farms):
            for j, sensor_type in enumerate(sensor_types):
                sensor, created = SensorNode.objects.get_or_create(
                    node_id=f'{sensor_type.upper()}_{farm.name[:3]}_{i+1}_{j+1}',
                    defaults={
                        'farm': farm,
                        'sensor_type': sensor_type,
                        'location_description': f'{sensor_type.title()} sensor in {farm.name}',
                        'is_active': True
                    }
                )
                sensors.append(sensor)
                if created:
                    self.stdout.write(f'Created sensor: {sensor.node_id}')

        # Create sample readings for the last 24 hours
        now = timezone.now()
        for sensor in sensors:
            # Generate readings for the last 24 hours (one per hour)
            for hours_ago in range(24, 0, -1):
                timestamp = now - timedelta(hours=hours_ago)
                
                # Generate realistic values based on sensor type
                if sensor.sensor_type == 'temperature':
                    value = random.uniform(18, 32)  # 18-32°C
                    unit = '°C'
                elif sensor.sensor_type == 'humidity':
                    value = random.uniform(40, 85)  # 40-85%
                    unit = '%'
                elif sensor.sensor_type == 'soil_moisture':
                    value = random.uniform(20, 80)  # 20-80%
                    unit = '%'
                elif sensor.sensor_type == 'ph_level':
                    value = random.uniform(5.5, 7.5)  # 5.5-7.5 pH
                    unit = 'pH'
                elif sensor.sensor_type == 'light_intensity':
                    value = random.uniform(200, 1200)  # 200-1200 lux
                    unit = 'lux'
                else:
                    value = random.uniform(0, 100)
                    unit = 'units'
                
                reading = SensorReading.objects.create(
                    sensor=sensor,
                    value=round(value, 2),
                    unit=unit,
                    timestamp=timestamp,
                    battery_level=random.uniform(60, 100),
                    signal_strength=random.randint(-80, -30)
                )
                
        self.stdout.write(f'Created {SensorReading.objects.count()} sensor readings')

        # Create some sample alerts
        alert_messages = [
            'High temperature detected in greenhouse',
            'Low soil moisture in field A',
            'pH level outside optimal range',
            'Low battery warning for sensor node',
            'Humidity levels too high'
        ]
        
        for i in range(5):
            Alert.objects.create(
                farm=random.choice(farms),
                sensor=random.choice(sensors),
                message=random.choice(alert_messages),
                severity=random.choice(['low', 'medium', 'high']),
                is_resolved=random.choice([True, False])
            )
        
        self.stdout.write(f'Created {Alert.objects.count()} alerts')
        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write('You can now log in with username: admin, password: admin123')
