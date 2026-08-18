import pandas as pd
import numpy as np
from scipy import stats
from app.logger import logger

def detect_and_correct_types(df):
    audit = []
    df_clean = df.copy()
    for col in df_clean.columns:
        if df_clean[col].dtype == 'object':
            non_nulls = df_clean[col].dropna().astype(str)
            if len(non_nulls) > 0:
                try:
                    num_converted = pd.to_numeric(non_nulls, errors='coerce')
                    if num_converted.notna().sum() / len(non_nulls) > 0.8:
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                        audit.append(f"Converted '{col}' to numeric.")
                        continue
                except Exception: pass
                try:
                    date_converted = pd.to_datetime(non_nulls, errors='coerce')
                    if date_converted.notna().sum() / len(non_nulls) > 0.8:
                        df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
                        audit.append(f"Converted '{col}' to datetime.")
                        continue
                except Exception: pass
    return df_clean, audit

def clean_formatting_and_categoricals(df):
    audit = []
    df_clean = df.copy()
    new_cols = [str(c).strip().replace(' ', '_') for c in df_clean.columns]
    if new_cols != list(df_clean.columns):
        df_clean.columns = new_cols
        audit.append("Standardized column names (stripped whitespace, replaced spaces with '_').")
    for col in df_clean.select_dtypes(include=['object']).columns:
        b_uniq = df_clean[col].nunique()
        df_clean[col] = df_clean[col].astype(str).str.strip().replace({'nan': np.nan, 'None': np.nan, '': np.nan})
        a_uniq = df_clean[col].nunique()
        if b_uniq != a_uniq:
            audit.append(f"Standardized categoricals in '{col}'.")
    return df_clean, audit

def handle_missing_data(df, numeric_strategy='mean', categorical_strategy='mode'):
    audit = []
    df_clean = df.copy()
    if df_clean.isna().sum().sum() == 0:
        return df_clean, ["No missing values detected."]
    for col in df_clean.columns:
        m_cnt = df_clean[col].isna().sum()
        if m_cnt > 0:
            if pd.api.types.is_numeric_dtype(df_clean[col]):
                if numeric_strategy == 'mean':
                    val = df_clean[col].mean()
                    df_clean[col] = df_clean[col].fillna(val)
                    audit.append(f"Imputed {m_cnt} missing values in '{col}' with MEAN ({val:.2f}).")
                elif numeric_strategy == 'median':
                    val = df_clean[col].median()
                    df_clean[col] = df_clean[col].fillna(val)
                    audit.append(f"Imputed {m_cnt} missing values in '{col}' with MEDIAN ({val:.2f}).")
                elif numeric_strategy == 'zero':
                    df_clean[col] = df_clean[col].fillna(0)
                    audit.append(f"Imputed {m_cnt} missing values in '{col}' with 0.")
                elif numeric_strategy == 'drop':
                    df_clean = df_clean.dropna(subset=[col])
                    audit.append(f"Dropped rows with missing values in '{col}'.")
            else:
                if categorical_strategy == 'mode' and not df_clean[col].mode().empty:
                    val = df_clean[col].mode()[0]
                    df_clean[col] = df_clean[col].fillna(val)
                    audit.append(f"Imputed {m_cnt} missing values in '{col}' with MODE ('{val}').")
                elif categorical_strategy == 'constant':
                    df_clean[col] = df_clean[col].fillna("Unknown")
                    audit.append(f"Imputed {m_cnt} missing values in '{col}' with 'Unknown'.")
                elif categorical_strategy == 'drop':
                    df_clean = df_clean.dropna(subset=[col])
                    audit.append(f"Dropped rows with missing values in '{col}'.")
    return df_clean, audit

def remove_duplicate_records(df):
    audit = []
    df_clean = df.copy()
    dups = df_clean.duplicated().sum()
    if dups > 0:
        df_clean = df_clean.drop_duplicates().reset_index(drop=True)
        audit.append(f"Removed {dups} duplicate record(s).")
    else: audit.append("No duplicate records found.")
    return df_clean, audit

def remove_outliers_statistical(df, method='IQR', threshold=1.5):
    audit = []
    df_clean = df.copy()
    num_cols = df_clean.select_dtypes(include=[np.number]).columns.tolist()
    initial_rows = len(df_clean)
    outlier_mask = pd.Series(False, index=df_clean.index)
    for col in num_cols:
        series = df_clean[col].dropna()
        if len(series) == 0: continue
        if method == 'IQR':
            q1, q3 = series.quantile(0.25), series.quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                low, high = q1 - (threshold * iqr), q3 + (threshold * iqr)
                col_o = (df_clean[col] < low) | (df_clean[col] > high)
                outlier_mask |= col_o
                if col_o.sum() > 0: audit.append(f"Detected {col_o.sum()} outlier(s) in '{col}' using IQR.")
        elif method == 'Z-score':
            std = series.std()
            if std > 0:
                z = np.abs((df_clean[col] - series.mean()) / std)
                col_o = z > threshold
                outlier_mask |= col_o
                if col_o.sum() > 0: audit.append(f"Detected {col_o.sum()} outlier(s) in '{col}' using Z-score.")
    total_o = outlier_mask.sum()
    if total_o > 0:
        df_clean = df_clean[~outlier_mask].reset_index(drop=True)
        audit.append(f"Eliminated {total_o} total outlier row(s) (Rows reduced: {initial_rows} -> {len(df_clean)}).")
    else: audit.append(f"No statistical outliers detected using {method}.")
    return df_clean, audit

def full_preprocessing_pipeline(df, numeric_missing='mean', categorical_missing='mode', outlier_method='IQR', outlier_threshold=1.5):
    full_audit = []
    d1, a1 = detect_and_correct_types(df)
    full_audit.extend(a1)
    d2, a2 = clean_formatting_and_categoricals(d1)
    full_audit.extend(a2)
    d3, a3 = handle_missing_data(d2, numeric_strategy=numeric_missing, categorical_strategy=categorical_missing)
    full_audit.extend(a3)
    d4, a4 = remove_duplicate_records(d3)
    full_audit.extend(a4)
    d5, a5 = remove_outliers_statistical(d4, method=outlier_method, threshold=outlier_threshold)
    full_audit.extend(a5)
    return d5, full_audit
