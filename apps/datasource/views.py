import pandas as pd
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from .forms import DataSourceForm
from .models import DataSource
from users.decorators import role_required
import os

@login_required
@role_required(['admin', 'analyst'])
def upload_source(request):
    if request.method == 'POST':
        form = DataSourceForm(request.POST, request.FILES)
        if form.is_valid():
            data_source = form.save(commit=False)
            data_source.uploaded_by = request.user
            data_source.save()
            return redirect('datasource:preview', pk=data_source.pk)
    else:
        form = DataSourceForm()
    return render(request, 'datasource/upload.html', {'form': form})

from etl.services import ETLPipeline

@login_required
def preview_source(request, pk):
    data_source = get_object_or_404(DataSource, pk=pk)
    
    try:
        pipeline = ETLPipeline(data_source.pk)
        df = pipeline.extract()
    except Exception as e:
        df = None
        error_msg = str(e)
    
    if df is not None:
        # Get first 10 rows
        preview_data = df.head(10).to_html(classes='table table-striped table-hover')
        columns = df.columns.tolist()
        num_rows = len(df)
    else:
        preview_data = f"No preview available. Error: {error_msg if 'error_msg' in locals() else 'Check configuration.'}"
        columns = []
        num_rows = 0

    return render(request, 'datasource/preview.html', {
        'data_source': data_source,
        'preview_data': preview_data,
        'columns': columns,
        'num_rows': num_rows
    })

@login_required
@role_required(['admin', 'analyst'])
def merge_sources(request):
    sources = DataSource.objects.filter(uploaded_by=request.user)
    
    if request.method == 'POST':
        selected_pks = request.POST.getlist('selected_sources')
        merge_type = request.POST.get('merge_type') # 'join' or 'append'
        merge_column = request.POST.get('merge_column')
        new_name = request.POST.get('new_name')
        
        if len(selected_pks) < 2:
            messages.error(request, "Please select at least two sources to merge.")
            return redirect('datasource:merge')

        # Load dataframes
        dfs = []
        for pk in selected_pks:
            ds = DataSource.objects.get(pk=pk)
            pipeline = ETLPipeline(ds.pk)
            df = pipeline.extract()
            dfs.append(df)
        
        try:
            if merge_type == 'append':
                # Vertical stacking (Union)
                merged_df = pd.concat(dfs, ignore_index=True)
            else:
                # Horizontal Joining (Join)
                target_col = merge_column.strip().lower()
                merged_df = dfs[0]
                for next_df in dfs[1:]:
                    merged_df = pd.merge(merged_df, next_df, on=target_col, how='outer')
            
            # Save merged data to a new CSV file
            new_file_name = f"merged_{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}.csv"
            media_path = os.path.join(settings.MEDIA_ROOT, 'data_sources', new_file_name)
            os.makedirs(os.path.dirname(media_path), exist_ok=True)
            merged_df.to_csv(media_path, index=False)
            
            # Create new DataSource entry
            new_source = DataSource.objects.create(
                name=new_name,
                source_type='csv',
                file=f"data_sources/{new_file_name}",
                uploaded_by=request.user
            )
            
            messages.success(request, f"Sources {merge_type}ed successfully into '{new_name}'")
            return redirect('datasource:preview', pk=new_source.pk)
            
        except Exception as e:
            messages.error(request, f"Operation failed: {str(e)}")
            return redirect('datasource:merge')

    return render(request, 'datasource/merge.html', {'sources': sources})

from django.contrib.auth.models import User

@login_required
def list_sources(request):
    # Show sources owned by user OR shared with user
    sources = DataSource.objects.filter(uploaded_by=request.user) | DataSource.objects.filter(collaborators=request.user)
    return render(request, 'datasource/list.html', {'sources': sources.distinct()})

@login_required
def share_source(request, pk):
    source = get_object_or_404(DataSource, pk=pk, uploaded_by=request.user)
    users = User.objects.exclude(pk=request.user.pk)
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        target_user = get_object_or_404(User, pk=user_id)
        
        if action == 'add':
            source.collaborators.add(target_user)
            messages.success(request, f"Shared with {target_user.username}")
        elif action == 'remove':
            source.collaborators.remove(target_user)
            messages.info(request, f"Removed {target_user.username}")
            
        return redirect('datasource:share', pk=source.pk)

    return render(request, 'datasource/share.html', {
        'source': source,
        'users': users,
        'collaborators': source.collaborators.all()
    })

@login_required
@role_required(['admin', 'analyst'])
def delete_source(request, pk):
    source = get_object_or_404(DataSource, pk=pk, uploaded_by=request.user)
    if request.method == 'POST':
        source.delete()
        return redirect('datasource:list')
    return render(request, 'datasource/confirm_delete.html', {'source': source})
