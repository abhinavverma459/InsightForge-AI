import pandas as pd
import numpy as np

def get_dataset_summary(df):
    summary = {
        "num_rows": df.shape[0],
        "num_cols": df.shape[1],
        "total_cells": df.size,
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
        "numeric_columns": df.select_dtypes(include=[np.number]).columns.tolist(),
        "categorical_columns": df.select_dtypes(include=['object', 'category']).columns.tolist(),
        "datetime_columns": df.select_dtypes(include=['datetime64', 'datetime']).columns.tolist(),
    }
    return summary

def get_statistical_report(df):
    num_df = df.select_dtypes(include=[np.number])
    num_summary = pd.DataFrame()
    if not num_df.empty:
        num_summary = num_df.describe().T
        num_summary['median'] = num_df.median()
        num_summary['skewness'] = num_df.skew()
        num_summary['kurtosis'] = num_df.kurt()
        num_summary = num_summary.round(3)
        
    cat_df = df.select_dtypes(include=['object', 'category'])
    cat_summary = pd.DataFrame()
    if not cat_df.empty:
        cat_summary = cat_df.describe().T
        cat_summary['unique_count'] = cat_df.nunique()
        cat_summary['top_mode'] = cat_df.mode().iloc[0] if not cat_df.mode().empty else np.nan
        
    return num_summary, cat_summary

def get_missing_value_analysis(df):
    missing_count = df.isna().sum()
    missing_pct = (missing_count / len(df)) * 100 if len(df) > 0 else missing_count * 0
    missing_df = pd.DataFrame({
        'Column': df.columns,
        'Missing Count': missing_count.values,
        'Missing Percentage (%)': missing_pct.round(2).values,
        'Data Type': df.dtypes.astype(str).values
    })
    missing_df = missing_df.sort_values(by='Missing Count', ascending=False).reset_index(drop=True)
    total_missing = missing_count.sum()
    total_missing_pct = round((total_missing / df.size) * 100, 2) if df.size > 0 else 0
    
    return missing_df, total_missing, total_missing_pct

def get_duplicate_report(df):
    dup_rows = df.duplicated().sum()
    dup_pct = round((dup_rows / len(df)) * 100, 2) if len(df) > 0 else 0
    return {
        "duplicate_rows": int(dup_rows),
        "duplicate_percentage": dup_pct
    }

def get_correlation_matrix(df):
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] > 1:
        return num_df.corr().round(3)
    return pd.DataFrame()

def get_feature_insights(df):
    insights = []
    for col in df.columns:
        unique_cnt = df[col].nunique()
        if unique_cnt == 1:
            insights.append(f"⚠️ Constant Column: '{col}' has only 1 unique value across all rows.")
        if unique_cnt == len(df) and len(df) > 1:
            insights.append(f"🔑 High Cardinality ID: '{col}' contains unique identifiers for every row.")
        if pd.api.types.is_numeric_dtype(df[col]):
            skew = df[col].skew()
            if abs(skew) > 1.5:
                insights.append(f"📊 Skewed Distribution: '{col}' is heavily skewed (Skewness = {skew:.2f}).")
    return insights
