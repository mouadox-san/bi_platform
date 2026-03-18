from django.db import models
from django.contrib.auth.models import User

class DataSource(models.Model):
    SOURCE_TYPES = [
        ('excel', 'Excel File'),
        ('csv', 'CSV File'),
        ('sql', 'SQL Database'),
        ('api', 'API Endpoint'),
    ]

    name = models.CharField(max_length=200)
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES, default='csv')
    file = models.FileField(upload_to="data_sources/", blank=True, null=True)
    connection_string = models.TextField(blank=True, null=True, help_text="Used for SQL or API sources")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_sources')
    collaborators = models.ManyToManyField(User, related_name='shared_sources', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
