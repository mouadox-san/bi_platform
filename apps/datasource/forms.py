from django import forms
from .models import DataSource

class DataSourceForm(forms.ModelForm):
    class Meta:
        model = DataSource
        fields = ['name', 'source_type', 'file', 'connection_string']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'source_type': forms.Select(attrs={'class': 'form-select', 'id': 'id_source_type'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'connection_string': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
