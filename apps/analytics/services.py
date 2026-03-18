import pandas as pd
from sqlalchemy import create_engine
from django.conf import settings

class KPIEngine:
    def __init__(self, table_name):
        self.table_name = table_name
        self.engine = create_engine(f"sqlite:///{settings.BASE_DIR}/warehouse.db")
        self.df = pd.read_sql(table_name, self.engine)

    def suggest_kpis(self):
        suggestions = []
        cols = self.df.columns.tolist()
        
        # Numeric columns
        numeric_cols = self.df.select_dtypes(include=['number']).columns.tolist()
        
        for col in numeric_cols:
            if 'revenue' in col or 'sales' in col or 'amount' in col:
                suggestions.append({
                    'name': f"Total {col.title()}",
                    'metric': 'SUM',
                    'column': col,
                    'description': f"Sum of {col}"
                })
                suggestions.append({
                    'name': f"Average {col.title()}",
                    'metric': 'AVG',
                    'column': col,
                    'description': f"Average of {col}"
                })
            elif 'profit' in col:
                suggestions.append({
                    'name': "Total Profit",
                    'metric': 'SUM',
                    'column': col,
                    'description': "Total profit generated"
                })
            else:
                # Default for other numeric
                suggestions.append({
                    'name': f"Average {col.title()}",
                    'metric': 'AVG',
                    'column': col,
                    'description': f"Average of {col}"
                })

        # Count records
        suggestions.append({
            'name': "Total Records",
            'metric': 'COUNT',
            'column': cols[0],
            'description': "Total number of entries"
        })
        
        return suggestions

    def calculate_kpi(self, metric, column):
        if metric == 'SUM':
            return self.df[column].sum()
        elif metric == 'AVG':
            return self.df[column].mean()
        elif metric == 'COUNT':
            return self.df[column].count()
        elif metric == 'MAX':
            return self.df[column].max()
        elif metric == 'MIN':
            return self.df[column].min()
        return None
