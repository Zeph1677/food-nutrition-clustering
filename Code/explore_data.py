import pandas as pd
import numpy as np

# Read the Excel file
file_path = "AFCD Release 3 - Nutrient profiles.xlsx"
df = pd.read_excel(file_path)

print("Dataset Shape:", df.shape)
print("\n" + "="*80)
print("Column Names:")
print(df.columns.tolist())
print("\n" + "="*80)
print("Data Types:")
print(df.dtypes)
print("\n" + "="*80)
print("First 5 rows:")
print(df.head())
print("\n" + "="*80)
print("Missing Values:")
print(df.isnull().sum())
print("\n" + "="*80)
print("Dataset Info Summary:")
print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
