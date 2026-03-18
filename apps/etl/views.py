from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datasource.models import DataSource
from .services import ETLPipeline
from analytics.services import KPIEngine

@login_required
def run_etl(request, pk):
    data_source = get_object_or_404(DataSource, pk=pk)
    pipeline = ETLPipeline(data_source.pk)
    table_name = pipeline.run()
    
    # Suggest KPIs
    engine = KPIEngine(table_name)
    suggested_kpis = engine.suggest_kpis()
    
    # Calculate values for suggestions
    for kpi in suggested_kpis:
        kpi['value'] = engine.calculate_kpi(kpi['metric'], kpi['column'])
    
    return render(request, 'etl/success.html', {
        'data_source': data_source,
        'table_name': table_name,
        'quality_report': pipeline.quality_report,
        'suggested_kpis': suggested_kpis
    })
