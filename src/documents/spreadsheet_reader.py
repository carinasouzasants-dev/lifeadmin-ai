from io import BytesIO
from typing import BinaryIO

import pandas as pd


def read_csv_file(file: BinaryIO) -> pd.DataFrame:
    """
    Read a CSV file and return its contents as a DataFrame.
    """

    return pd.read_csv(file)


def read_excel_file(file: BinaryIO) -> pd.DataFrame:
    """
    Read an Excel file and return its contents as a DataFrame.
    """

    return pd.read_excel(BytesIO(file.read()))