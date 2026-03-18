from django.db import models
from django.contrib.auth.models import User
from datasource.models import DataSource

class Dashboard(models.Model):
    name = models.CharField(max_length=200)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_dashboards')
    collaborators = models.ManyToManyField(User, related_name='shared_dashboards', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Widget(models.Model):
    CHART_TYPES = [
        ('bar', 'Bar Chart'),
        ('line', 'Line Chart'),
        ('pie', 'Pie Chart'),
        ('scatter', 'Scatter Plot'),
        ('heatmap', 'Heatmap'),
    ]

    dashboard = models.ForeignKey(Dashboard, related_name='widgets', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    chart_type = models.CharField(max_length=20, choices=CHART_TYPES)
    data_source = models.ForeignKey(DataSource, on_delete=models.CASCADE)
    table_name = models.CharField(max_length=200) # The fact table name
    x_axis = models.CharField(max_length=100)
    y_axis = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.chart_type})"
