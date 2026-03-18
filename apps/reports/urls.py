from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('pdf/<int:pk>/', views.generate_pdf_report, name='pdf_report'),
]
