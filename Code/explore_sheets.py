import pandas as pd

# List all sheets
file_path = "AFCD Release 3 - Nutrient profiles.xlsx"
xls = pd.ExcelFile(file_path)
print("Sheet names:", xls.sheet_names)
print("\n" + "="*80)

# Try reading each sheet
for sheet in xls.sheet_names:
    print(f"\nSheet: {sheet}")
    try:
        df = pd.read_excel(file_path, sheet_name=sheet)
        print(f"Shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()[:10]}")  # First 10 columns
        print(df.head(3))
    except Exception as e:
        print(f"Error: {e}")
