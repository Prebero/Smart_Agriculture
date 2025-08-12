from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'farms', views.FarmViewSet, basename='farm')
router.register(r'sensors', views.SensorNodeViewSet, basename='sensor')
router.register(r'readings', views.SensorReadingViewSet, basename='reading')
router.register(r'alerts', views.AlertViewSet, basename='alert')

urlpatterns = [
    # API routes
    path('', include(router.urls)),
    path('sensor-data/', views.sensor_data_ingestion, name='sensor_data_ingestion'),
    path('dashboard-stats/', views.dashboard_stats, name='dashboard_stats'),
    path('chart-data/', views.sensor_chart_data, name='sensor_chart_data'),
]