import pandas as pd
import numpy as np

# Read the main data sheet correctly - row 0 contains headers
file_path = "AFCD Release 3 - Nutrient profiles.xlsx"
df = pd.read_excel(file_path, sheet_name='All solids & liquids per 100 g', header=0)

# Remove the first row if it's redundant
if df.iloc[0, 0] == 'Public Food Key':
    df = df.iloc[1:].reset_index(drop=True)

print("Dataset Shape:", df.shape)
print("\n" + "="*80)
print("Column Names (first 20):")
print(df.columns.tolist()[:20])
print("\n" + "="*80)

# Convert numeric columns
numeric_cols = df.columns[2:]  # Skip first two columns
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

print("Data Types Summary:")
print(f"Object columns: {df.select_dtypes(include='object').columns.tolist()}")
print(f"Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}")

print("\n" + "="*80)
print("First 5 rows (first 10 columns):")
print(df.iloc[:5, :10])

print("\n" + "="*80)
print("Numeric summary (first 10 numeric columns):")
print(df.select_dtypes(include=[np.number]).describe().iloc[:, :10])

print("\n" + "="*80)
print("Missing Values Summary:")
null_count = df.isnull().sum()
print(f"Columns with no missing values: {len(null_count[null_count == 0])}")
print(f"Columns with some missing values: {len(null_count[null_count > 0])}")
print(f"Total missing cells: {df.isnull().sum().sum()}")

print("\n" + "="*80)
print("Total rows:", len(df))
print("Total columns:", len(df.columns))
