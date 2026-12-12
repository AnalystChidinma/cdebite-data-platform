
from pathlib import Path

import pandas as pd


SAMPLES_DIR = Path(__file__).parent / "samples"


def profile_workbook(file_path):

    print("\n" + "=" * 70)
    print(f"WORKBOOK: {file_path.stem}")
    print("=" * 70)

    worksheets = pd.read_excel(
        file_path,
        sheet_name=None,
    )

    for sheet_name, df in worksheets.items():

        print(f"\nWorksheet: {sheet_name}")
        print(f"Total rows: {len(df):,}")
        print(f"Total columns: {len(df.columns)}")

        summary = pd.DataFrame({
            "data_type": df.dtypes.astype(str),
            "null_count": df.isna().sum(),
            "null_percentage": (
                df.isna().mean() * 100
            ).round(2),
            "distinct_values": df.nunique(),
        })

        print("\nCOLUMN PROFILING")
        print(summary.to_string())

        print("\nDUPLICATE ANALYSIS")
        print(f"Exact duplicates: {df.duplicated().sum()}")

        print("\nNUMERICAL STATISTICS")
        print(df.describe().to_string())

        print("\nCATEGORICAL DISTRIBUTION")

        for column in df.select_dtypes(
            include=["object", "string"]
        ).columns:

            if df[column].nunique() <= 20:
                print(f"\nColumn: {column}")
                print(df[column].value_counts().to_string())


def main():

    for file_path in sorted(SAMPLES_DIR.glob("*.xlsx")):
        profile_workbook(file_path)


if __name__ == "__main__":
    main()
