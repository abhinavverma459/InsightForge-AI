import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

def create_bar_chart(df, x_col, y_col=None, color_col=None, title=None):
    if y_col:
        fig = px.bar(df, x=x_col, y=y_col, color=color_col, title=title or f"{y_col} by {x_col}")
    else:
        fig = px.histogram(df, x=x_col, color=color_col, title=title or f"Count of {x_col}")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_line_chart(df, x_col, y_col, color_col=None, title=None):
    fig = px.line(df, x=x_col, y=y_col, color=color_col, title=title or f"{y_col} over {x_col}")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_pie_chart(df, names_col, values_col=None, title=None):
    if values_col:
        fig = px.pie(df, names=names_col, values=values_col, title=title or f"Distribution of {values_col} by {names_col}", hole=0.4)
    else:
        counts = df[names_col].value_counts().reset_index()
        counts.columns = [names_col, 'count']
        fig = px.pie(counts, names=names_col, values='count', title=title or f"Distribution of {names_col}", hole=0.4)
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_histogram(df, x_col, nbins=30, color_col=None, title=None):
    fig = px.histogram(df, x=x_col, nbins=nbins, color=color_col, title=title or f"Histogram of {x_col}", marginal="box")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_scatter_plot(df, x_col, y_col, color_col=None, title=None):
    fig = px.scatter(df, x=x_col, y=y_col, color=color_col, title=title or f"{y_col} vs {x_col}")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_box_plot(df, x_col, y_col=None, color_col=None, title=None):
    fig = px.box(df, x=x_col, y=y_col, color=color_col, title=title or f"Box Plot of {y_col or x_col}", points="outliers")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_heatmap(df, title=None):
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] < 2:
        return None
    corr = num_df.corr().round(2)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale="Blues", title=title or "Correlation Matrix Heatmap")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_area_chart(df, x_col, y_col, color_col=None, title=None):
    fig = px.area(df, x=x_col, y=y_col, color=color_col, title=title or f"Area Chart of {y_col} over {x_col}")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_count_plot(df, x_col, color_col=None, title=None):
    fig = px.histogram(df, x=x_col, color=color_col, title=title or f"Count Plot of {x_col}")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_time_series(df, date_col, value_col, title=None):
    df_sorted = df.sort_values(by=date_col)
    fig = px.line(df_sorted, x=date_col, y=value_col, title=title or f"Time Series: {value_col} over Time")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=50, b=20))
    return fig
