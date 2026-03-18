from django.urls import path
from . import views

app_name = 'etl'

urlpatterns = [
    path('run/<int:pk>/', views.run_etl, name='run'),
]
