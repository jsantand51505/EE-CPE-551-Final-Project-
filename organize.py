"""
This file reads, checks, and combines the 6 csv files

Project: City Weather Analysis
Author: Abygail Seslowsky
"""

from pathlib import Path #used to find files
import pandas as pd #used to make tables

columns = (
    "Date", "City", "Max Temp (F)", "Min Temp (F)", "Precip (in)", "Wind Speed (mph)"
)

def load_city_csv(path):
    """
    Reads one city's csv file and checks that it's usable
    """
    path = Path(path)

    #making sure data is readable
    try: 
        data = pd.read_csv(path)
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Weather file not found: {path}") from error
    except pd.errors.EmptyDataError as error:
        raise ValueError(f"Weather file is empty: {path}") from error
    
    missing = set(columns) - set(data.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")

    #checks if file has no data
    if data.empty: 
        raise ValueError(f"{path.name} has no rows")
    
    #checks if any boxes are empty
    if data[list(columns)].isna().any().any():
        raise ValueError(f"{path.name} has missing values")

    #makes file reads date as actual date instead of just text
    try:
        data["Date"] = pd.to_datetime(data["Date"], format="%Y-%m-%d")
    except ValueError as error:
        raise ValueError(f"{path.name} has an invalid date") from error
    return data


def organize(folder):
    """
    Combines every csv in folder into one table, sorted by city and date
    """

    #makes a list of csv files
    paths = sorted(Path(folder).glob("*.csv"))
    if not paths:
        raise FileNotFoundError(f"No CSV files found in: {folder}")

    #opens each file and puts them into big table
    combined = pd.concat((load_city_csv(path) for path in paths), ignore_index=True)

    #sorts by city then date
    return combined.sort_values(["City", "Date"], ignore_index=True)


#lets me test just this file
if __name__ == "__main__":
    print(organize(Path(__file__).parent / "data"))