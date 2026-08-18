import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np

def render_kpi_card(title, value, subtitle=None, icon="📈"):
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border: 1px solid #334155; border-radius: 12px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="color: #94a3b8; font-size: 0.9rem; font-weight: 600;">{title}</span>
                <span style="font-size: 1.5rem;">{icon}</span>
            </div>
            <div style="color: #f8fafc; font-size: 1.8rem; font-weight: 700; margin-top: 8px;">{value}</div>
            <div style="color: #64748b; font-size: 0.8rem; margin-top: 4px;">{subtitle or ''}</div>
        </div>
    """, unsafe_allow_html=True)

def render_power_bi_dashboard(df):
    st.markdown("## 📊 Power BI Style Executive Dashboard")
    st.markdown("---")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Total Records", f"{len(df):,}", "Active Rows in Dataset", "👥")
    with col2:
        render_kpi_card("Total Columns", f"{df.shape[1]}", "Numeric & Categorical", "📌")
    with col3:
        missing_total = df.isna().sum().sum()
        pct = (missing_total / df.size) * 100 if df.size > 0 else 0
        render_kpi_card("Missing Values", f"{missing_total:,}", f"{pct:.1f}% of total cells", "🚨")
    with col4:
        num_cols = len(df.select_dtypes(include=[np.number]).columns)
        render_kpi_card("Numeric Metrics", f"{num_cols}", f"Out of {df.shape[1]} total columns", "🔢")
        
    st.markdown("###")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    d_col1, d_col2 = st.columns(2)
    
    with d_col1:
        st.markdown("#### 📈 Key Trend / Top Metric Distribution")
        if numeric_cols and categorical_cols:
            cat_col = categorical_cols[0]
            num_col = numeric_cols[0]
            grouped = df.groupby(cat_col)[num_col].sum().nlargest(10).reset_index()
            fig_bar = px.bar(grouped, x=cat_col, y=num_col, color=num_col, color_continuous_scale="Viridis", title=f"Top 10 {cat_col} by {num_col}")
            fig_bar.update_layout(template="plotly_dark", height=380)
            st.plotly_chart(fig_bar, use_container_width=True)
        elif numeric_cols:
            fig_hist = px.histogram(df, x=numeric_cols[0], marginal="box", color_discrete_sequence=["#3b82f6"], title=f"Distribution of {numeric_cols[0]}")
            fig_hist.update_layout(template="plotly_dark", height=380)
            st.plotly_chart(fig_hist, use_container_width=True)
            
    with d_col2:
        st.markdown("#### 🍰 Categorical Breakdown")
        if categorical_cols:
            cat_col = categorical_cols[0]
            counts = df[cat_col].value_counts().nlargest(7).reset_index()
            counts.columns = [cat_col, 'Count']
            fig_pie = px.pie(counts, names=cat_col, values='Count', hole=0.4, title=f"Breakdown by {cat_col}")
            fig_pie.update_layout(template="plotly_dark", height=380)
            st.plotly_chart(fig_pie, use_container_width=True)
        elif len(numeric_cols) > 1:
            fig_scatter = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], color_discrete_sequence=["#ec4899"], title=f"{numeric_cols[1]} vs {numeric_cols[0]}")
            fig_scatter.update_layout(template="plotly_dark", height=380)
            st.plotly_chart(fig_scatter, use_container_width=True)
            
    st.markdown("###")
    
    if len(numeric_cols) >= 2:
        st.markdown("#### 🔥 Feature Correlation Visualizer")
        corr = df[numeric_cols].corr().round(2)
        fig_heat = px.imshow(corr, text_auto=True, color_continuous_scale="magma", title="Numeric Correlation Matrix")
        fig_heat.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig_heat, use_container_width=True)
