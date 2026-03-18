from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Dashboard, Widget
from datasource.models import DataSource
from .services import ChartGenerator
from sqlalchemy import create_engine
from django.conf import settings
import pandas as pd

from django.contrib.auth.models import User
from django.contrib import messages

@login_required
def list_dashboards(request):
    # Show dashboards owned by user OR shared with user
    dashboards = Dashboard.objects.filter(user=request.user) | Dashboard.objects.filter(collaborators=request.user)
    return render(request, 'dashboard/list.html', {'dashboards': dashboards.distinct()})

@login_required
def share_dashboard(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk, user=request.user)
    users = User.objects.exclude(pk=request.user.pk)
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        target_user = get_object_or_404(User, pk=user_id)
        
        if action == 'add':
            dashboard.collaborators.add(target_user)
            messages.success(request, f"Shared with {target_user.username}")
        elif action == 'remove':
            dashboard.collaborators.remove(target_user)
            messages.info(request, f"Removed {target_user.username}")
            
        return redirect('dashboard:share', pk=dashboard.pk)

    return render(request, 'dashboard/share.html', {
        'dashboard': dashboard,
        'users': users,
        'collaborators': dashboard.collaborators.all()
    })

@login_required
def create_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        dashboard = Dashboard.objects.create(name=name, user=request.user)
        return redirect('dashboard:view', pk=dashboard.pk)
    return render(request, 'dashboard/create.html')

@login_required
def delete_dashboard(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk, user=request.user)
    if request.method == 'POST':
        dashboard.delete()
        return redirect('dashboard:list')
    return render(request, 'dashboard/confirm_delete.html', {'dashboard': dashboard})

@login_required
def view_dashboard(request, pk):
    # Allow owner OR collaborators
    dashboard = get_object_or_404(Dashboard, pk=pk)
    if dashboard.user != request.user and request.user not in dashboard.collaborators.all():
        messages.error(request, "You don't have access to this dashboard.")
        return redirect('dashboard:list')
    
    widgets = dashboard.widgets.all()
    
    rendered_widgets = []
    for widget in widgets:
        generator = ChartGenerator(widget.table_name)
        chart_html = generator.generate_chart(
            widget.chart_type, 
            widget.x_axis, 
            widget.y_axis, 
            widget.title
        )
        rendered_widgets.append({
            'widget': widget,
            'chart_html': chart_html
        })
        
    return render(request, 'dashboard/view.html', {
        'dashboard': dashboard,
        'widgets': rendered_widgets
    })

@login_required
def add_widget(request, dashboard_pk):
    dashboard = get_object_or_404(Dashboard, pk=dashboard_pk)
    if dashboard.user != request.user and request.user not in dashboard.collaborators.all():
        messages.error(request, "You don't have access to this dashboard.")
        return redirect('dashboard:list')
    
    # Pre-fetch columns for data sources user can access (own + shared)
    data_sources = DataSource.objects.filter(uploaded_by=request.user) | DataSource.objects.filter(collaborators=request.user)
    data_sources = data_sources.distinct()
    source_columns = {}
    for ds in data_sources:
        try:
            pipeline = ChartGenerator(f"fact_{ds.name.lower().replace(' ', '_')}")
            source_columns[ds.pk] = list(pipeline.df.columns)
        except:
            source_columns[ds.pk] = []

    if request.method == 'POST':
        title = request.POST.get('title')
        chart_type = request.POST.get('chart_type')
        data_source_id = request.POST.get('data_source')
        x_axis = request.POST.get('x_axis')
        y_axis = request.POST.get('y_axis')
        
        data_source = DataSource.objects.get(pk=data_source_id)
        table_name = f"fact_{data_source.name.lower().replace(' ', '_')}"
        
        Widget.objects.create(
            dashboard=dashboard,
            title=title,
            chart_type=chart_type,
            data_source=data_source,
            table_name=table_name,
            x_axis=x_axis,
            y_axis=y_axis
        )
        return redirect('dashboard:view', pk=dashboard.pk)
    
    # Get columns for each data source to help with selection
    # (Simplified for now: user just types the column name)
    return render(request, 'dashboard/add_widget.html', {
        'dashboard': dashboard,
        'data_sources': data_sources,
        'chart_types': Widget.CHART_TYPES,
        'source_columns': source_columns
    })

@login_required
def update_widget(request, pk):
    widget = get_object_or_404(Widget, pk=pk)
    dashboard = widget.dashboard
    # Allow owner OR collaborators
    if dashboard.user != request.user and request.user not in dashboard.collaborators.all():
        messages.error(request, "You don't have access to this widget.")
        return redirect('dashboard:list')

    data_sources = DataSource.objects.filter(uploaded_by=request.user) | DataSource.objects.filter(collaborators=request.user)
    data_sources = data_sources.distinct()
    
    # Pre-fetch columns
    source_columns = {}
    for ds in data_sources:
        try:
            pipeline = ChartGenerator(f"fact_{ds.name.lower().replace(' ', '_')}")
            source_columns[ds.pk] = list(pipeline.df.columns)
        except:
            source_columns[ds.pk] = []

    if request.method == 'POST':
        widget.title = request.POST.get('title')
        widget.chart_type = request.POST.get('chart_type')
        data_source_id = request.POST.get('data_source')
        widget.x_axis = request.POST.get('x_axis')
        widget.y_axis = request.POST.get('y_axis')
        
        widget.data_source = DataSource.objects.get(pk=data_source_id)
        widget.table_name = f"fact_{widget.data_source.name.lower().replace(' ', '_')}"
        widget.save()
        return redirect('dashboard:view', pk=dashboard.pk)
    
    return render(request, 'dashboard/update_widget.html', {
        'widget': widget,
        'dashboard': dashboard,
        'data_sources': data_sources,
        'chart_types': Widget.CHART_TYPES,
        'source_columns': source_columns
    })

@login_required
def delete_widget(request, pk):
    widget = get_object_or_404(Widget, pk=pk)
    dashboard = widget.dashboard
    # Allow owner OR collaborators
    if dashboard.user != request.user and request.user not in dashboard.collaborators.all():
        messages.error(request, "You don't have access to this widget.")
        return redirect('dashboard:list')
        
    dashboard_pk = dashboard.pk
    widget.delete()
    return redirect('dashboard:view', pk=dashboard_pk)
