from pathlib import Path

import pyarrow.parquet as pq


SAMPLE_DIR = Path(__file__).parent / "samples"


def inspect_parquet(file_path: Path) -> None:
    """Inspect the schema and metadata of a Parquet file."""

    parquet_file = pq.ParquetFile(file_path)
    metadata = parquet_file.metadata

    print("\n" + "=" * 70)
    print(f"Dataset: {file_path.stem}")
    print("=" * 70)

    print(f"File size: {file_path.stat().st_size / 1024:.2f} KiB")
    print(f"Total rows: {metadata.num_rows:,}")
    print(f"Logical columns: {len(parquet_file.schema_arrow)}")
    print(f"Physical columns: {metadata.num_columns}")
    print(f"Row groups: {metadata.num_row_groups}")
    print(f"Parquet version: {metadata.format_version}")
    print(f"Created by: {metadata.created_by}")

    print("\nColumn Schema:")

    for field in parquet_file.schema_arrow:
        print(
            f"{field.name:25} "
            f"{str(field.type):30} "
            f"Nullable: {field.nullable}"
        )

    compression = {
        metadata.row_group(i).column(j).compression
        for i in range(metadata.num_row_groups)
        for j in range(metadata.num_columns)
    }

    print(f"\nCompression codecs: {', '.join(sorted(compression))}")


def main():
    files = sorted(SAMPLE_DIR.glob("*.parquet"))

    if not files:
        raise FileNotFoundError(
            f"No Parquet files found in {SAMPLE_DIR}"
        )

    for file_path in files:
        inspect_parquet(file_path)


if __name__ == "__main__":
    main()