import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from django.conf import settings

class ChartGenerator:
    def __init__(self, table_name):
        self.engine = create_engine(f"sqlite:///{settings.BASE_DIR}/warehouse.db")
        self.df = pd.read_sql(table_name, self.engine)

    def generate_chart(self, chart_type, x_axis, y_axis, title):
        if chart_type == 'bar':
            fig = px.bar(self.df, x=x_axis, y=y_axis, title=title)
        elif chart_type == 'line':
            fig = px.line(self.df, x=x_axis, y=y_axis, title=title)
        elif chart_type == 'pie':
            fig = px.pie(self.df, names=x_axis, values=y_axis, title=title)
        elif chart_type == 'scatter':
            fig = px.scatter(self.df, x=x_axis, y=y_axis, title=title)
        elif chart_type == 'heatmap':
            # Basic heatmap using density heatmap
            fig = px.density_heatmap(self.df, x=x_axis, y=y_axis, title=title)
        else:
            return None
        
        return fig.to_html(full_html=False, include_plotlyjs='cdn')
