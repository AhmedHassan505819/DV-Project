"""Loading helpers for the US Accidents dataset.

The raw CSV is ~3 GB. We stream it once into a compressed Parquet file with an
explicit schema, so every later notebook loads the full dataset in seconds and
column types never depend on what pandas guesses from the first rows.
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "US_Accidents_March23.csv"
RAW_PARQUET = PROJECT_ROOT / "data" / "interim" / "us_accidents_raw.parquet"

# Columns kept as text on purpose: date/time strings are parsed in the cleaning
# notebook, because their inconsistent formats are a documented cleaning issue.
STRING_COLS = [
    "ID", "Source", "Start_Time", "End_Time", "Description", "Street", "City",
    "County", "State", "Zipcode", "Country", "Timezone", "Airport_Code",
    "Weather_Timestamp", "Wind_Direction", "Weather_Condition",
    "Sunrise_Sunset", "Civil_Twilight", "Nautical_Twilight", "Astronomical_Twilight",
]
FLOAT_COLS = [
    "Start_Lat", "Start_Lng", "End_Lat", "End_Lng", "Distance(mi)",
    "Temperature(F)", "Wind_Chill(F)", "Humidity(%)", "Pressure(in)",
    "Visibility(mi)", "Wind_Speed(mph)", "Precipitation(in)",
]
BOOL_COLS = [
    "Amenity", "Bump", "Crossing", "Give_Way", "Junction", "No_Exit", "Railway",
    "Roundabout", "Station", "Stop", "Traffic_Calming", "Traffic_Signal", "Turning_Loop",
]
INT_COLS = ["Severity"]

SCHEMA = {
    **{c: pa.string() for c in STRING_COLS},
    **{c: pa.float64() for c in FLOAT_COLS},
    **{c: pa.bool_() for c in BOOL_COLS},
    **{c: pa.int8() for c in INT_COLS},
}


def csv_to_parquet(csv_path: Path = RAW_CSV, parquet_path: Path = RAW_PARQUET,
                   block_size_mb: int = 64) -> dict:
    """Stream the raw CSV into Parquet batch by batch (never holds the full CSV in memory)."""
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    reader = pacsv.open_csv(
        csv_path,
        read_options=pacsv.ReadOptions(block_size=block_size_mb * 1024 * 1024),
        convert_options=pacsv.ConvertOptions(column_types=SCHEMA, strings_can_be_null=True),
    )
    rows = 0
    with pq.ParquetWriter(parquet_path, reader.schema, compression="zstd") as writer:
        for batch in reader:
            writer.write_batch(batch)
            rows += batch.num_rows
    return {
        "rows": rows,
        "seconds": round(time.perf_counter() - start, 1),
        "csv_mb": round(csv_path.stat().st_size / 1e6, 1),
        "parquet_mb": round(parquet_path.stat().st_size / 1e6, 1),
    }


def load_raw(parquet_path: Path = RAW_PARQUET, columns: list[str] | None = None) -> pd.DataFrame:
    """Load the raw dataset; text columns use Arrow-backed strings to keep memory low."""
    if not parquet_path.exists():
        csv_to_parquet(parquet_path=parquet_path)
    table = pq.read_table(parquet_path, columns=columns)
    return table.to_pandas(types_mapper={pa.string(): pd.StringDtype("pyarrow")}.get)


if __name__ == "__main__":
    print(csv_to_parquet())
