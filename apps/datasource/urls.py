from django.urls import path
from . import views

app_name = 'datasource'

urlpatterns = [
    path('', views.list_sources, name='list'),
    path('upload/', views.upload_source, name='upload'),
    path('preview/<int:pk>/', views.preview_source, name='preview'),
    path('delete/<int:pk>/', views.delete_source, name='delete'),
    path('merge/', views.merge_sources, name='merge'),
    path('share/<int:pk>/', views.share_source, name='share'),
]



