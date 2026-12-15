import pandas as pd

# Load the original dataset
df = pd.read_csv("indian_medicine_data.csv")

# Select only the columns we need (WITHOUT the 'id' column)
cleaned = df[['name', 'manufacturer_name', 'pack_size_label',
              'short_composition1', 'short_composition2']].copy()

cleaned = cleaned.rename(columns={
    'manufacturer_name': 'manufacturer',
    'pack_size_label': 'pack_size',
    'short_composition1': 'composition1',
    'short_composition2': 'composition2'
})

# Save the cleaned file WITHOUT the 'id' column
cleaned.to_csv("medicines_cleaned_v2.csv", index=False)

print("✅ medicines_cleaned_v2.csv created! (No ID column this time)")
print(cleaned.head())