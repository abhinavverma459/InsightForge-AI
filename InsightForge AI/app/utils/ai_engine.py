import pandas as pd
import numpy as np

def generate_ai_insights(df, audit_trail=None):
    findings = []
    anomalies = []
    trends = []
    recommendations = []
    
    num_rows, num_cols = df.shape
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    findings.append(f"The dataset contains **{num_rows:,} records** across **{num_cols} features** ({len(numeric_cols)} numeric, {len(categorical_cols)} categorical).")
    
    missing_total = df.isna().sum().sum()
    if missing_total == 0:
        findings.append("✅ Data Quality is **100% complete** with 0 missing cells.")
    else:
        anomalies.append(f"⚠️ Identified **{missing_total:,} missing value(s)** ({(missing_total/df.size)*100:.1f}% overall missing rate).")
        recommendations.append("Apply missing value imputation strategy (Mean/Median for numeric, Mode for categorical) before modeling.")
        
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        strong_pairs = []
        for i in range(len(numeric_cols)):
            for j in range(i+1, len(numeric_cols)):
                c1, c2 = numeric_cols[i], numeric_cols[j]
                val = corr.loc[c1, c2]
                if abs(val) > 0.6:
                    strong_pairs.append((c1, c2, val))
        if strong_pairs:
            for c1, c2, val in strong_pairs[:3]:
                rel_type = "positive" if val > 0 else "negative"
                trends.append(f"📈 Strong {rel_type} correlation ({val:.2f}) detected between **'{c1}'** and **'{c2}'**.")
                
        for col in numeric_cols:
            skew = df[col].skew()
            if abs(skew) > 1.5:
                anomalies.append(f"📊 Feature **'{col}'** exhibits heavy distribution skewness ({skew:.2f}).")
                recommendations.append(f"Consider log-transformation or PowerTransform on '{col}' prior to regression algorithms.")
                
    for col in categorical_cols:
        top_val = df[col].mode().iloc[0] if not df[col].mode().empty else "N/A"
        top_cnt = (df[col] == top_val).sum()
        pct = (top_cnt / num_rows) * 100 if num_rows > 0 else 0
        if pct > 60:
            trends.append(f"🎯 Dominant Category: **'{top_val}'** represents **{pct:.1f}%** of all records in categorical feature **'{col}'**.")
            
    recommendations.append("Export the cleaned dataset and Power BI dashboard for executive stakeholder reporting.")
    recommendations.append("Monitor high correlation features to eliminate potential multicollinearity in predictive models.")
    
    return {
        "findings": findings,
        "anomalies": anomalies,
        "trends": trends,
        "recommendations": recommendations
    }
