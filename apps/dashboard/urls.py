from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.list_dashboards, name='list'),
    path('create/', views.create_dashboard, name='create'),
    path('delete/<int:pk>/', views.delete_dashboard, name='delete'),
    path('share/<int:pk>/', views.share_dashboard, name='share'),
    path('<int:pk>/', views.view_dashboard, name='view'),
    path('<int:dashboard_pk>/add-widget/', views.add_widget, name='add_widget'),
    path('widget/update/<int:pk>/', views.update_widget, name='update_widget'),
    path('widget/delete/<int:pk>/', views.delete_widget, name='delete_widget'),
]
