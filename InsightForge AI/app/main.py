import os
import sys
from pathlib import Path

# Add project root directory to sys.path so imports work when running 'streamlit run app/main.py'
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import streamlit as st
import pandas as pd
import numpy as np
import io

from app.utils.data_loader import load_dataset
from app.utils.preprocessor import full_preprocessing_pipeline
from app.utils.merger import detect_common_columns, merge_multiple_datasets
from app.utils.eda import (
    get_dataset_summary, get_statistical_report,
    get_missing_value_analysis, get_duplicate_report,
    get_correlation_matrix, get_feature_insights
)
from app.utils.visualizer import (
    create_bar_chart, create_line_chart, create_pie_chart,
    create_histogram, create_scatter_plot, create_box_plot,
    create_heatmap, create_area_chart, create_count_plot, create_time_series
)
from app.utils.dashboard import render_power_bi_dashboard
from app.utils.ai_engine import generate_ai_insights
from app.utils.pdf_generator import generate_pdf_report

st.set_page_config(
    page_title="AI Data Analytics Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main {
        background-color: #0f172a;
        color: #f8fafc;
    }
    .stButton>button {
        background-color: #2563eb;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 16px;
        font-weight: 600;
    }
    .stButton>button:hover {
        background-color: #1d4ed8;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px;
        background-color: #1e293b;
        color: #94a3b8;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2563eb !important;
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("⚡ AI-Powered Data Analytics Platform")
st.markdown("##### *Production-Ready Ingestion, Automated Preprocessing, Multi-File Join, EDA, Plotly Charts, Power BI Dashboard & AI Insights*")

st.sidebar.header("📁 Data Ingestion")
uploaded_files = st.sidebar.file_uploader(
    "Upload Datasets (CSV, Excel, PDF)",
    type=["csv", "xlsx", "xls", "pdf"],
    accept_multiple_files=True
)

if not uploaded_files:
    st.info("👋 Welcome to the AI Data Analytics Platform! Please upload one or more data files using the left sidebar to begin.")
    st.markdown("""
    ### 🌟 Core Capabilities
    - **Multi-Format Ingestion:** Load CSV, Excel (.xlsx/.xls), and PDF tables/text simultaneously.
    - **Automated Data Cleaning:** Type correction, missing value imputation, duplicate removal, formatting standardization, IQR & Z-score outlier detection.
    - **Intelligent Multi-File Merging:** Automatic common column detection & join operations (Inner, Left, Right, Outer).
    - **Exploratory Data Analysis (EDA):** Statistical summaries, missing data matrices, correlation heatmaps, feature skewness alerts.
    - **Interactive Visualizations:** 10+ custom Plotly charts with customizable axes and filters.
    - **Power BI Style Dashboard:** Executive KPI cards, trend breakdowns, category insights, dark mode theme.
    - **AI-Powered Insights:** Automatic anomaly detection, pattern recognition, and strategic business recommendations.
    - **Export Engine:** Download cleaned datasets (CSV/Excel) and complete executive PDF reports.
    """)
else:
    if 'raw_dfs' not in st.session_state or st.sidebar.button("🔄 Reload Files"):
        raw_dfs = {}
        file_logs = []
        for file in uploaded_files:
            df, cols, log_msg = load_dataset(file)
            if df is not None:
                raw_dfs[file.name] = df
                file_logs.append(f"**{file.name}**: {log_msg} ({df.shape[0]} rows, {df.shape[1]} cols)")
            else:
                st.error(f"Failed to load `{file.name}`: {log_msg}")
        st.session_state['raw_dfs'] = raw_dfs
        st.session_state['file_logs'] = file_logs

    raw_dfs = st.session_state.get('raw_dfs', {})
    
    if raw_dfs:
        if len(raw_dfs) > 1:
            st.sidebar.subheader("🔗 Multi-File Merge Configuration")
            join_type = st.sidebar.selectbox("Join Operation", ["inner", "left", "right", "outer"], index=0)
            common_cols = detect_common_columns(raw_dfs)
            selected_join_cols = st.sidebar.multiselect("Join Columns (Leave empty for auto-detect)", options=common_cols, default=common_cols)
            
            merged_df, merge_log = merge_multiple_datasets(raw_dfs, join_type=join_type, on_columns=selected_join_cols)
            working_df = merged_df
            st.session_state['merge_log'] = merge_log
        else:
            first_key = list(raw_dfs.keys())[0]
            working_df = raw_dfs[first_key]

        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "📁 Ingestion & Merge",
            "🧹 Preprocessing",
            "📊 EDA Reports",
            "🎨 Interactive Visuals",
            "📈 Power BI Dashboard",
            "🤖 AI Insights",
            "📥 Export & PDF Report"
        ])

        with tab1:
            st.subheader("📁 Uploaded Files & Dataset Status")
            for log in st.session_state.get('file_logs', []):
                st.markdown(f"- {log}")
                
            if len(raw_dfs) > 1:
                st.success("✅ Multi-file merge completed successfully!")
                st.info(st.session_state.get('merge_log', ''))
                
            st.subheader("Preview Dataset")
            st.dataframe(working_df.head(50), use_container_width=True)

        with tab2:
            st.subheader("🧹 Automated Data Preprocessing & Cleaning")
            
            st.markdown("#### Preprocessing Settings")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                num_miss = st.selectbox("Numeric Missing Strategy", ["mean", "median", "zero", "drop"], index=0)
            with c2:
                cat_miss = st.selectbox("Categorical Missing Strategy", ["mode", "constant", "drop"], index=0)
            with c3:
                out_method = st.selectbox("Outlier Detection Method", ["IQR", "Z-score"], index=0)
            with c4:
                out_thresh = st.number_input("Outlier Threshold", value=1.5 if out_method == "IQR" else 3.0, step=0.1)
                
            if st.button("🚀 Run Preprocessing Pipeline"):
                with st.spinner("Processing dataset..."):
                    cleaned_df, audit_trail = full_preprocessing_pipeline(
                        working_df,
                        numeric_missing=num_miss,
                        categorical_missing=cat_miss,
                        outlier_method=out_method,
                        outlier_threshold=out_thresh
                    )
                    st.session_state['cleaned_df'] = cleaned_df
                    st.session_state['audit_trail'] = audit_trail
                st.success("Preprocessing completed!")

            cleaned_df = st.session_state.get('cleaned_df', working_df)
            audit_trail = st.session_state.get('audit_trail', ["Default uncleaned view displayed. Click 'Run Preprocessing Pipeline' to execute."])

            st.markdown("#### Audit Log of Cleaning Actions")
            for item in audit_trail:
                st.markdown(f"- {item}")
                
            st.markdown("#### Cleaned Dataset Preview")
            st.dataframe(cleaned_df.head(50), use_container_width=True)

        with tab3:
            st.subheader("📊 Exploratory Data Analysis (EDA)")
            active_df = st.session_state.get('cleaned_df', working_df)
            
            summary = get_dataset_summary(active_df)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Rows", f"{summary['num_rows']:,}")
            m2.metric("Columns", summary['num_cols'])
            m3.metric("Memory Usage", f"{summary['memory_mb']} MB")
            m4.metric("Total Cells", f"{summary['total_cells']:,}")
            
            st.markdown("### Feature Insights & Warnings")
            insights = get_feature_insights(active_df)
            if insights:
                for ins in insights:
                    st.markdown(ins)
            else:
                st.success("No dataset warnings or high skewness anomalies detected!")

            tab_s1, tab_s2, tab_s3, tab_s4 = st.tabs(["Statistical Summary", "Missing Value Analysis", "Duplicates", "Correlation Matrix"])
            
            with tab_s1:
                num_sum, cat_sum = get_statistical_report(active_df)
                if not num_sum.empty:
                    st.markdown("#### Numeric Summary")
                    st.dataframe(num_sum, use_container_width=True)
                if not cat_sum.empty:
                    st.markdown("#### Categorical Summary")
                    st.dataframe(cat_sum, use_container_width=True)
                    
            with tab_s2:
                miss_df, total_m, total_m_pct = get_missing_value_analysis(active_df)
                st.markdown(f"**Total Missing Cells:** {total_m:,} ({total_m_pct}%)")
                st.dataframe(miss_df, use_container_width=True)
                
            with tab_s3:
                dup_info = get_duplicate_report(active_df)
                st.write(f"**Duplicate Rows:** {dup_info['duplicate_rows']} ({dup_info['duplicate_percentage']}%)")
                
            with tab_s4:
                corr_df = get_correlation_matrix(active_df)
                if not corr_df.empty:
                    st.dataframe(corr_df, use_container_width=True)
                else:
                    st.info("Insufficient numeric columns for correlation matrix.")

        with tab4:
            st.subheader("🎨 Interactive Plotly Visualizations Builder")
            active_df = st.session_state.get('cleaned_df', working_df)
            
            c_left, c_right = st.columns([1, 3])
            with c_left:
                chart_type = st.selectbox("Select Chart Type", [
                    "Bar Chart", "Line Chart", "Pie Chart", "Histogram",
                    "Scatter Plot", "Box Plot", "Heatmap", "Area Chart",
                    "Count Plot", "Time-Series Graph"
                ])
                
                cols = list(active_df.columns)
                x_axis = st.selectbox("X-Axis", options=cols, index=0)
                y_axis = st.selectbox("Y-Axis", options=[None] + cols, index=1 if len(cols) > 1 else 0)
                color_dim = st.selectbox("Color Dimension (Optional)", options=[None] + cols, index=0)
                
            with c_right:
                fig = None
                if chart_type == "Bar Chart":
                    fig = create_bar_chart(active_df, x_axis, y_axis, color_col=color_dim)
                elif chart_type == "Line Chart" and y_axis:
                    fig = create_line_chart(active_df, x_axis, y_axis, color_col=color_dim)
                elif chart_type == "Pie Chart":
                    fig = create_pie_chart(active_df, x_axis, y_axis)
                elif chart_type == "Histogram":
                    fig = create_histogram(active_df, x_axis, color_col=color_dim)
                elif chart_type == "Scatter Plot" and y_axis:
                    fig = create_scatter_plot(active_df, x_axis, y_axis, color_col=color_dim)
                elif chart_type == "Box Plot":
                    fig = create_box_plot(active_df, x_axis, y_axis, color_col=color_dim)
                elif chart_type == "Heatmap":
                    fig = create_heatmap(active_df)
                elif chart_type == "Area Chart" and y_axis:
                    fig = create_area_chart(active_df, x_axis, y_axis, color_col=color_dim)
                elif chart_type == "Count Plot":
                    fig = create_count_plot(active_df, x_axis, color_col=color_dim)
                elif chart_type == "Time-Series Graph" and y_axis:
                    fig = create_time_series(active_df, x_axis, y_axis)
                    
                if fig:
                    st.plotly_chart(fig, use_container_width=True)

        with tab5:
            active_df = st.session_state.get('cleaned_df', working_df)
            render_power_bi_dashboard(active_df)

        with tab6:
            st.subheader("🤖 AI-Powered Data Intelligence & Actionable Insights")
            active_df = st.session_state.get('cleaned_df', working_df)
            audit_trail = st.session_state.get('audit_trail', [])
            
            ai_res = generate_ai_insights(active_df, audit_trail)
            st.session_state['ai_res'] = ai_res
            
            i1, i2 = st.columns(2)
            with i1:
                st.markdown("#### 🔍 Key Findings")
                for f in ai_res['findings']:
                    st.markdown(f"- {f}")
                st.markdown("#### 📈 Trends & Patterns")
                for t in ai_res['trends']:
                    st.markdown(f"- {t}")
            with i2:
                st.markdown("#### ⚠️ Quality Issues & Anomalies")
                for a in ai_res['anomalies']:
                    st.markdown(f"- {a}")
                st.markdown("#### 💡 Actionable Business Recommendations")
                for r in ai_res['recommendations']:
                    st.markdown(f"- {r}")

        with tab7:
            st.subheader("📥 Export Datasets & Executive PDF Report")
            active_df = st.session_state.get('cleaned_df', working_df)
            audit_trail = st.session_state.get('audit_trail', [])
            ai_res = st.session_state.get('ai_res', generate_ai_insights(active_df))
            
            ex1, ex2, ex3 = st.columns(3)
            
            with ex1:
                st.markdown("#### 📄 Export Cleaned CSV")
                csv_data = active_df.to_csv(index=False).encode('utf-8')
                st.download_button("Download CSV", data=csv_data, file_name="cleaned_dataset.csv", mime="text/csv")
                
            with ex2:
                st.markdown("#### 📊 Export Cleaned Excel")
                buffer_excel = io.BytesIO()
                with pd.ExcelWriter(buffer_excel, engine='openpyxl') as writer:
                    active_df.to_excel(writer, index=False, sheet_name='Cleaned_Data')
                st.download_button("Download Excel", data=buffer_excel.getvalue(), file_name="cleaned_dataset.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                
            with ex3:
                st.markdown("#### 📑 Export Executive PDF Report")
                if st.button("Generate PDF Report"):
                    with st.spinner("Building PDF Report with ReportLab..."):
                        pdf_bytes = generate_pdf_report(active_df, audit_trail, ai_res)
                        st.session_state['pdf_bytes'] = pdf_bytes
                    st.success("PDF Report generated!")
                    
                if 'pdf_bytes' in st.session_state:
                    st.download_button("Download Executive PDF", data=st.session_state['pdf_bytes'], file_name="AI_Analytics_Executive_Report.pdf", mime="application/pdf")
