from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from agriculture import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('agriculture.urls')),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('', RedirectView.as_view(url='/dashboard/', permanent=True)),
]