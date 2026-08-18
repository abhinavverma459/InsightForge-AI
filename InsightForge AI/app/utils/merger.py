import pandas as pd
import numpy as np

def detect_common_columns(dfs_dict):
    if not dfs_dict or len(dfs_dict) < 2: return []
    col_sets = [set(df.columns) for df in dfs_dict.values()]
    return list(set.intersection(*col_sets))

def merge_multiple_datasets(dfs_dict, join_type='inner', on_columns=None):
    if not dfs_dict: return None, "No datasets provided for merge."
    keys = list(dfs_dict.keys())
    if len(keys) == 1: return dfs_dict[keys[0]], f"Single dataset '{keys[0]}' loaded."
    common_cols = detect_common_columns(dfs_dict)
    if on_columns is None or len(on_columns) == 0:
        on_columns = common_cols if common_cols else None
    merged_df = None
    audit_msg = []
    for i, (fname, df) in enumerate(dfs_dict.items()):
        if i == 0:
            merged_df = df.copy()
            audit_msg.append(f"Base dataset: '{fname}' ({df.shape[0]} rows, {df.shape[1]} cols)")
        else:
            prev_shape = merged_df.shape
            if on_columns and all(c in df.columns for c in on_columns) and all(c in merged_df.columns for c in on_columns):
                merged_df = pd.merge(merged_df, df, on=on_columns, how=join_type, suffixes=('', f'_{fname}'))
                audit_msg.append(f"Merged '{fname}' using {join_type.upper()} join on {on_columns}. Shape: {prev_shape} -> {merged_df.shape}")
            else:
                merged_df = pd.concat([merged_df, df], axis=0, ignore_index=True)
                audit_msg.append(f"Concatenated '{fname}' along rows. Shape: {prev_shape} -> {merged_df.shape}")
    dups = merged_df.duplicated().sum()
    if dups > 0:
        merged_df = merged_df.drop_duplicates().reset_index(drop=True)
        audit_msg.append(f"Removed {dups} duplicate record(s) post-merge.")
    return merged_df, "\n".join(audit_msg)
