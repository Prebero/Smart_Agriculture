from django.contrib import admin
from .models import Farm, SensorNode, SensorReading, Alert

@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'area_hectares', 'owner', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'owner']
    search_fields = ['name', 'location']
    readonly_fields = ['created_at']

@admin.register(SensorNode)
class SensorNodeAdmin(admin.ModelAdmin):
    list_display = ['node_id', 'farm', 'sensor_type', 'is_active', 'last_maintenance']
    list_filter = ['sensor_type', 'is_active', 'farm']
    search_fields = ['node_id', 'farm__name']
    readonly_fields = ['created_at']

@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ['sensor', 'value', 'unit', 'timestamp', 'battery_level']
    list_filter = ['sensor__sensor_type', 'timestamp', 'sensor__farm']
    search_fields = ['sensor__node_id']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['farm', 'severity', 'is_resolved', 'created_at', 'message_preview']
    list_filter = ['severity', 'is_resolved', 'created_at']
    search_fields = ['farm__name', 'message']
    readonly_fields = ['created_at']
    
    def message_preview(self, obj):
        return obj.message[:50] + "..." if len(obj.message) > 50 else obj.message
    message_preview.short_description = "Message Preview"

