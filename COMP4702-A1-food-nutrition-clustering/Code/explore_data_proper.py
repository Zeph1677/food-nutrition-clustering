import pandas as pd
import numpy as np

# Read the main data sheet with proper header
file_path = "AFCD Release 3 - Nutrient profiles.xlsx"
df = pd.read_excel(file_path, sheet_name='All solids & liquids per 100 g', header=1)

print("Dataset Shape:", df.shape)
print("\n" + "="*80)
print("Column Names (first 20):")
print(df.columns.tolist()[:20])
print("\n" + "="*80)
print("Data Types (first 20):")
print(df.dtypes.head(20))
print("\n" + "="*80)
print("First 3 rows (first 10 columns):")
print(df.iloc[:3, :10])
print("\n" + "="*80)
print("Missing Values (first 20 columns):")
print(df.isnull().sum().head(20))
print("\n" + "="*80)
print("Dataset Info:")
print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}")
print(f"Object columns: {len(df.select_dtypes(include='object').columns)}")

# Check for food names/identifiers
print("\n" + "="*80)
print("First column name:", df.columns[0])
print("First 5 values of first column:")
print(df.iloc[:5, 0])
