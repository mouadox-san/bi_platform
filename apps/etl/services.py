import pandas as pd
from sqlalchemy import create_engine
from django.conf import settings
from datasource.models import DataSource
from quality.services import QualityChecker
import os

import requests

class ETLPipeline:
    def __init__(self, data_source_id):
        self.data_source = DataSource.objects.get(pk=data_source_id)
        self.df = None
        self.quality_report = {}
        self.engine = create_engine(f"sqlite:///{settings.BASE_DIR}/warehouse.db")

    def extract(self):
        source_type = self.data_source.source_type
        
        if source_type in ['csv', 'excel'] and self.data_source.file:
            file_path = self.data_source.file.path
            if source_type == 'csv':
                # sep=None with engine='python' allows pandas to auto-detect the separator
                self.df = pd.read_csv(file_path, sep=None, engine='python')
            elif source_type == 'excel':
                self.df = pd.read_excel(file_path)
        
        elif source_type == 'sql' and self.data_source.connection_string:
            # Format: 'postgresql://user:pass@host:port/dbname' or 'sqlite:///path/to/db'
            # For SQL, we also need a table name to read from. 
            # (Assuming the connection string includes it or user provides it elsewhere)
            # Simplified: user provides table name in 'connection_string' like 'db_url|table_name'
            parts = self.data_source.connection_string.split('|')
            conn_url = parts[0]
            table_name = parts[1] if len(parts) > 1 else 'data'
            temp_engine = create_engine(conn_url)
            self.df = pd.read_sql(table_name, temp_engine)
            
        elif source_type == 'api' and self.data_source.connection_string:
            # Format: 'https://api.example.com/data'
            response = requests.get(self.data_source.connection_string)
            data = response.json()
            # If the response is a dict with a key like 'results' or 'data', 
            # we try to find it; otherwise, we assume it's a list.
            if isinstance(data, dict):
                for key in ['results', 'data', 'records']:
                    if key in data and isinstance(data[key], list):
                        data = data[key]
                        break
            self.df = pd.DataFrame(data)
        
        if self.df is not None:
            # Clean column names: remove BOM, strip spaces, lowercase
            self.df.columns = [c.encode('ascii', 'ignore').decode('ascii').strip().lower() for c in self.df.columns]
            
            # Run quality check right after extraction
            checker = QualityChecker(self.df)
            self.quality_report = checker.get_full_report()
            # Clean data before transformation
            self.df = checker.clean_data()
        
        return self.df

    def transform(self):
        if self.df is None:
            self.extract()
        
        # Basic transformations
        self.df = self.df.dropna()
        
        # Example of automatic transformation based on column names (as per guide)
        cols = [c.lower() for c in self.df.columns]
        self.df.columns = cols
        
        if 'revenue' in cols and 'cost' in cols:
            self.df['profit'] = self.df['revenue'] - self.df['cost']
        
        return self.df

    def load(self, table_name=None):
        if self.df is None:
            self.transform()
        
        if table_name is None:
            table_name = f"fact_{self.data_source.name.lower().replace(' ', '_')}"
        
        self.df.to_sql(table_name, self.engine, if_exists='replace', index=False)
        return table_name

    def run(self):
        self.extract()
        self.transform()
        return self.load()
