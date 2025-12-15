import pandas as pd
import sys


def compare_csv_files(file1_path, file2_path):
    """
    Compare two single-column CSV files and print the differences.

    Args:
        file1_path (str): Path to the first CSV file
        file2_path (str): Path to the second CSV file
    """
    try:
        # Read the CSV files
        df1 = pd.read_csv(file1_path)
        df2 = pd.read_csv(file2_path)

        # Get the column name (assuming both have the same column name)
        col_name = df1.columns[0]

        # Convert to sets for easier comparison
        set1 = set(df1[col_name].dropna())
        set2 = set(df2[col_name].dropna())

        # Find differences
        only_in_file1 = set1 - set2
        only_in_file2 = set2 - set1
        common = set1 & set2

        # Print results
        print(f"Comparing '{file1_path}' and '{file2_path}'")
        print(f"Column: {col_name}")
        print("-" * 50)

        print(f"Total items in {file1_path}: {len(set1)}")
        print(f"Total items in {file2_path}: {len(set2)}")
        print(f"Common items: {len(common)}")
        print()

        if only_in_file1:
            print(f"Items only in {file1_path} ({len(only_in_file1)} items):")
            # for item in sorted(only_in_file1):
            #     print(f"  - {item}")
            print()
        else:
            print(f"No items found only in {file1_path}")
            print()

        if only_in_file2:
            print(f"Items only in {file2_path} ({len(only_in_file2)} items):")
            for item in sorted(only_in_file2):
                print(f"  - {item}")
            print()
        else:
            print(f"No items found only in {file2_path}")
            print()

        if not only_in_file1 and not only_in_file2:
            print("The files contain identical data!")

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except pd.errors.EmptyDataError:
        print("Error: One of the CSV files is empty")
    except Exception as e:
        print(f"Error: {e}")


def main():
    if len(sys.argv) != 3:
        print("Usage: python csv_diff.py <file1.csv> <file2.csv>")
        print("Example: python csv_diff.py data1.csv data2.csv")
        print("Note: Files will be looked for in the 'records' folder")
        return

    # Add the records folder path
    file1 = f"records/{sys.argv[1]}"
    file2 = f"records/{sys.argv[2]}"

    compare_csv_files(file1, file2)


if __name__ == "__main__":
    main()