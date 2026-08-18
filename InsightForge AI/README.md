# ⚡ AI-Powered Data Analytics Platform

A professional, production-ready, modular AI-powered Data Analytics software built using Python and Streamlit with a modern, responsive interface.

---

## 🌟 Features Overview

1. **Multi-Format Ingestion & Smart Loading**
   - Support for CSV, Excel (`.xlsx` / `.xls`), and PDF (`pdfplumber` tables and text).
   - Simultaneous multi-file uploads.
   - Column identification prior to full data loading.

2. **Automated Backend Data Preprocessing & Cleaning**
   - Automatic type detection & type casting (numeric, datetime, categorical).
   - Missing value imputation (Mean, Median, Zero, Mode, Constant, or Row Dropping).
   - Exact duplicate record removal.
   - String whitespace trimming, column name standardization, and categorical formatting.
   - Outlier detection and elimination using statistical techniques (**IQR** or **Z-Score**).

3. **Multi-File Intelligent Merging & Consolidation**
   - Automatic detection of common columns across uploaded files.
   - Configurable Join Operations: `Inner`, `Left`, `Right`, `Outer`.
   - Automatic schema alignment and post-merge duplicate removal.

4. **Exploratory Data Analysis (EDA)**
   - Dataset overview (Shape, Memory, Total Cells, Data Types).
   - Detailed Statistical Summary (Describe, Median, Skewness, Kurtosis).
   - Missing Value Analysis Matrix.
   - Duplicate Rows Analysis.
   - Numeric Correlation Matrix.
   - Automated Feature Insights & Skewness Alerts.

5. **Interactive Visualizations Builder (Plotly)**
   - 10 Interactive Chart Types: Bar Chart, Line Chart, Pie Chart, Histogram, Scatter Plot, Box Plot, Heatmap, Area Chart, Count Plot, and Time-Series Graph.
   - Customizable X & Y Axes, Color Dimensions, and Plotly Dark/Light Templates.

6. **Power BI Style Executive Dashboard**
   - Sleek KPI cards for Total Records, Columns, Missing Values, and Numeric Metrics.
   - Trend Distribution charts, Categorical breakdowns, and Correlation Heatmaps.

7. **AI-Powered Data Intelligence & Actionable Insights**
   - Automated identification of key findings, data quality risks, distribution skewness, and category dominance.
   - Strategic actionable recommendations for data science modeling and business decision-making.

8. **Export Engine & Executive PDF Reporting**
   - Download cleaned datasets in CSV or Excel format.
   - Generate and download a comprehensive Executive PDF Report built with ReportLab containing dataset summaries, preprocessing audit logs, and AI insights.

---

## 🛠️ Installation & Setup

```bash
# 1. Navigate to project directory
cd "C:\Users\Hp\Desktop\InsightForge AI"

# 2. Create a virtual environment (optional)
python -m venv venv
venv\Scripts\activate

# 3. Install required dependencies
pip install -r requirements.txt

# 4. Launch the Streamlit application
streamlit run app/main.py
```

---

## 🏃 Run Commands

To launch the software, execute any of the following commands:

### 1. From Project Root (Recommended)
```bash
streamlit run app/main.py
```

### 2. From Inside `app/` Directory
```bash
cd app
streamlit run main.py
```

### 3. Builder Script Verification
```bash
python write_code.py
```

---

## 📁 Project Structure

```
InsightForge AI/
├── app/
│   ├── __init__.py
│   ├── main.py                     # Main Streamlit Entry Point & Tab UI
│   ├── config.py                   # Central Application Configurations
│   ├── logger.py                   # Central Logging Setup
│   └── utils/
│       ├── __init__.py
│       ├── data_loader.py          # CSV, Excel, and PDF Parsers
│       ├── preprocessor.py         # Type casting, Missing Imputation, Outlier Handling
│       ├── merger.py               # Multi-file join & schema consolidation
│       ├── eda.py                  # Statistical & Missing Value Summaries
│       ├── visualizer.py           # 10 Plotly Interactive Chart Generators
│       ├── dashboard.py            # Power BI Style KPI Cards & Layout
│       ├── ai_engine.py            # Automated AI Data Intelligence & Recommendations
│       └── pdf_generator.py        # Executive ReportLab PDF Generator
├── assets/                         # Static images and icons
├── reports/                        # Saved report outputs
├── tests/                          # Automated tests
├── write_code.py                   # Builder script
├── requirements.txt                # Python package dependencies
└── README.md                       # Comprehensive Documentation
```

