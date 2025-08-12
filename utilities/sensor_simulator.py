"""
Sensor Data Simulator
This script simulates IoT sensor data and sends it to the Django API
Run this script to generate dynamic sensor data
"""

import requests
import random
import time
import json
from datetime import datetime
import threading

class SensorSimulator:
    def __init__(self, base_url='http://127.0.0.1:8000'):
        self.base_url = base_url
        self.api_endpoint = f"{base_url}/api/sensor-data/"
        
        # Define sensor configurations
        self.sensors = [
            {
                'node_id': 'TEMP_001',
                'type': 'temperature',
                'unit': '°C',
                'min_val': 15,
                'max_val': 35,
                'current_val': 25
            },
            {
                'node_id': 'HUM_001',
                'type': 'humidity',
                'unit': '%',
                'min_val': 30,
                'max_val': 90,
                'current_val': 60
            },
            {
                'node_id': 'SOIL_001',
                'type': 'soil_moisture',
                'unit': '%',
                'min_val': 20,
                'max_val': 80,
                'current_val': 45
            },
            {
                'node_id': 'PH_001',
                'type': 'ph_level',
                'unit': 'pH',
                'min_val': 5.5,
                'max_val': 8.0,
                'current_val': 6.8
            },
            {
                'node_id': 'LIGHT_001',
                'type': 'light_intensity',
                'unit': 'lux',
                'min_val': 100,
                'max_val': 1000,
                'current_val': 400
            },
            {
                'node_id': 'CO2_001',
                'type': 'co2_level',
                'unit': 'ppm',
                'min_val': 300,
                'max_val': 1200,
                'current_val': 600
            }
        ]
    
    def generate_realistic_value(self, sensor):
        """Generate realistic sensor values with gradual changes"""
        current = sensor['current_val']
        min_val = sensor['min_val']
        max_val = sensor['max_val']
        
        # Generate small random change
        change = random.uniform(-2, 2)
        new_val = current + change
        
        # Keep within realistic bounds
        if new_val < min_val:
            new_val = min_val + random.uniform(0, 2)
        elif new_val > max_val:
            new_val = max_val - random.uniform(0, 2)
        
        # Update current value for next iteration
        sensor['current_val'] = round(new_val, 2)
        
        return sensor['current_val']
    
    def send_sensor_data(self, sensor):
        """Send data for a single sensor"""
        try:
            value = self.generate_realistic_value(sensor)
            battery = random.uniform(20, 100)  # Random battery level
            signal = random.randint(-80, -30)  # Random signal strength
            
            data = {
                'node_id': sensor['node_id'],
                'value': value,
                'unit': sensor['unit'],
                'battery_level': round(battery, 1),
                'signal_strength': signal
            }
            
            response = requests.post(self.api_endpoint, json=data)
            
            if response.status_code == 201:
                print(f"✅ {datetime.now().strftime('%H:%M:%S')} - {sensor['node_id']}: {value}{sensor['unit']}")
            else:
                print(f"❌ Failed to send data for {sensor['node_id']}: {response.text}")
        
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error for {sensor['node_id']}: {e}")
        except Exception as e:
            print(f"❌ Unexpected error for {sensor['node_id']}: {e}")
    
    def simulate_sensor(self, sensor, interval=30):
        """Simulate a single sensor in a separate thread"""
        while True:
            self.send_sensor_data(sensor)
            time.sleep(interval + random.uniform(-5, 5))  # Add some randomness
    
    def start_simulation(self, interval=30):
        """Start simulating all sensors"""
        print(f"🚀 Starting Smart Agriculture Sensor Simulation")
        print(f"📡 Sending data to: {self.api_endpoint}")
        print(f"⏱️  Interval: {interval} seconds (±5s random)")
        print("-" * 60)
        
        # Start a thread for each sensor
        for sensor in self.sensors:
            thread = threading.Thread(
                target=self.simulate_sensor, 
                args=(sensor, interval),
                daemon=True
            )
            thread.start()
            print(f"🌱 Started simulation for {sensor['node_id']} ({sensor['type']})")
        
        print("-" * 60)
        print("✨ All sensors are now running! Press Ctrl+C to stop.")
        
        try:
            # Keep the main thread alive
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Simulation stopped by user")

if __name__ == "__main__":
    simulator = SensorSimulator()
    
    # Test connection first
    try:
        response = requests.get(f"{simulator.base_url}/admin/")
        print("✅ Django server is running")
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to Django server. Make sure it's running on http://127.0.0.1:8000")
        exit(1)
    
    # Start simulation
    simulator.start_simulation(interval=30)  # Send data every 30 seconds