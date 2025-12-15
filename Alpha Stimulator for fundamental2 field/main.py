import pandas as pd
import numpy as np
import random


def modify_csv_values(input_file, output_file, num_changes=5, variation_percent=0.05):
    """
    Reads a CSV file and modifies a specified number of values in the second column
    by adding small random variations.

    Parameters:
    - input_file: path to input CSV file
    - output_file: path to output CSV file
    - num_changes: number of values to modify (default: 5)
    - variation_percent: percentage of variation to add (default: 5%)
    """

    # Read the CSV file
    df = pd.read_csv(input_file)

    # Make a copy to avoid modifying the original
    df_modified = df.copy()

    # Get the name of the second column
    second_column = df.columns[1]

    # Check if the second column contains numeric data
    if not pd.api.types.is_numeric_dtype(df[second_column]):
        print(f"Warning: Second column '{second_column}' is not numeric. Converting to numeric where possible.")
        df_modified[second_column] = pd.to_numeric(df_modified[second_column], errors='coerce')

    # Get valid indices (non-null values in the second column)
    valid_indices = df_modified[second_column].dropna().index.tolist()

    # Randomly select indices to modify
    if len(valid_indices) < num_changes:
        print(f"Warning: Only {len(valid_indices)} valid values available. Modifying all of them.")
        indices_to_modify = valid_indices
    else:
        indices_to_modify = random.sample(valid_indices, num_changes)

    print(f"Modifying values at rows: {indices_to_modify}")
    print("Original values:")
    for idx in indices_to_modify:
        print(f"  Row {idx}: {df_modified.loc[idx, second_column]}")

    # Modify the selected values
    for idx in indices_to_modify:
        original_value = df_modified.loc[idx, second_column]
        # Add random variation (positive or negative)
        variation = original_value * variation_percent * (2 * random.random() - 1)
        new_value = original_value + variation
        df_modified.loc[idx, second_column] = new_value

    print("\nModified values:")
    for idx in indices_to_modify:
        print(f"  Row {idx}: {df_modified.loc[idx, second_column]}")

    # Save the modified DataFrame
    df_modified.to_csv(output_file, index=False)
    print(f"\nModified CSV saved to: {output_file}")

    return df_modified


# Example usage
if __name__ == "__main__":
    # Replace with your actual file paths
    input_csv = "input.csv"
    output_csv = "submit.csv"

    # Modify 5 random values with 5% variation
    modified_df = modify_csv_values(input_csv, output_csv, num_changes=5, variation_percent=0.05)

    # Display first few rows to verify
    print("\nFirst 10 rows of modified data:")
    print(modified_df.head(10))