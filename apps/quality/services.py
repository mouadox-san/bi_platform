import pandas as pd
import numpy as np

class QualityChecker:
    def __init__(self, df):
        self.df = df
        self.report = {
            'missing_values': {},
            'duplicates': 0,
            'outliers': {},
            'total_rows': len(df)
        }

    def check_missing(self):
        missing = self.df.isnull().sum()
        self.report['missing_values'] = missing[missing > 0].to_dict()
        return self.report['missing_values']

    def check_duplicates(self):
        dups = self.df.duplicated().sum()
        self.report['duplicates'] = int(dups)
        return self.report['duplicates']

    def check_outliers(self):
        # Basic Z-score detection for numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            mean = self.df[col].mean()
            std = self.df[col].std()
            if std > 0:
                z_scores = (self.df[col] - mean) / std
                outliers_count = len(z_scores[np.abs(z_scores) > 3])
                if outliers_count > 0:
                    self.report['outliers'][col] = outliers_count
        return self.report['outliers']

    def get_full_report(self):
        self.check_missing()
        self.check_duplicates()
        self.check_outliers()
        return self.report

    def clean_data(self):
        # Simple cleaning: remove duplicates and fill missing with mean/mode or drop
        cleaned_df = self.df.drop_duplicates()
        # For this MVP, let's just drop rows with missing values
        cleaned_df = cleaned_df.dropna()
        return cleaned_df
