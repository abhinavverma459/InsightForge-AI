import pandas as pd
import numpy as np
import io
import pdfplumber
from app.logger import logger

def read_csv_file(file_obj):
    try:
        file_obj.seek(0)
        df_preview = pd.read_csv(file_obj, nrows=5)
        cols = list(df_preview.columns)
        file_obj.seek(0)
        df = pd.read_csv(file_obj)
        logger.info(f"Loaded CSV with shape: {df.shape}")
        return df, cols, "Successfully loaded CSV file."
    except Exception as e:
        logger.error(f"Error loading CSV: {str(e)}")
        return None, [], f"Error loading CSV: {str(e)}"

def read_excel_file(file_obj):
    try:
        file_obj.seek(0)
        excel_file = pd.ExcelFile(file_obj)
        sheet_name = excel_file.sheet_names[0]
        df_preview = pd.read_excel(excel_file, sheet_name=sheet_name, nrows=5)
        cols = list(df_preview.columns)
        file_obj.seek(0)
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        logger.info(f"Loaded Excel sheet '{sheet_name}' with shape: {df.shape}")
        return df, cols, f"Loaded Excel sheet '{sheet_name}'."
    except Exception as e:
        logger.error(f"Error loading Excel: {str(e)}")
        return None, [], f"Error loading Excel: {str(e)}"

def read_pdf_file(file_obj):
    try:
        file_obj.seek(0)
        tables = []
        with pdfplumber.open(file_obj) as pdf:
            for page in pdf.pages:
                extracted = page.extract_table()
                if extracted:
                    tables.extend(extracted)
        if tables and len(tables) > 1:
            header = [str(h).strip() if h is not None else f"Col_{i}" for i, h in enumerate(tables[0])]
            df = pd.DataFrame(tables[1:], columns=header)
            df.dropna(how='all', inplace=True)
            return df, list(df.columns), "Extracted structured tables from PDF."
        else:
            file_obj.seek(0)
            text_data = []
            with pdfplumber.open(file_obj) as pdf:
                for page in pdf.pages:
                    txt = page.extract_text()
                    if txt: text_data.append(txt)
            lines = [line.strip() for line in "\n".join(text_data).split("\n") if line.strip()]
            df = pd.DataFrame({"PDF_Content": lines})
            return df, list(df.columns), "Extracted text lines from PDF."
    except Exception as e:
        logger.error(f"Error loading PDF: {str(e)}")
        return None, [], f"Error loading PDF: {str(e)}"

def load_dataset(file_obj):
    name = file_obj.name.lower()
    if name.endswith(".csv"): return read_csv_file(file_obj)
    elif name.endswith((".xlsx", ".xls")): return read_excel_file(file_obj)
    elif name.endswith(".pdf"): return read_pdf_file(file_obj)
    else: return None, [], f"Unsupported format: {file_obj.name}"
