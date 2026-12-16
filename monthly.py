"""
This file calculates and prints the monthly weather data

Project: City Weather Analysis
Author: Abygail Seslowsky
"""

from pathlib import Path #used to find files
from organize import organize #the function from my first file

def monthly_stats(data):
    """
    Finds the data for every month of every year
    """
    #makes new columns for year, month, and each day's average temp
    data = data.assign(
        year=data["Date"].dt.year,
        month=data["Date"].dt.month,
        mean_temp=lambda frame: (frame["Max Temp (F)"] + frame["Min Temp (F)"]) / 2,
    )
    #puts each month's days in a group and does the math on each group
    return data.groupby(["year", "month"]).agg(
        avg_temp=("mean_temp", "mean"),
        high_temp=("Max Temp (F)", "max"),
        low_temp=("Min Temp (F)", "min"),
        avg_wind=("Wind Speed (mph)", "mean"),
        avg_daily_precip=("Precip (in)", "mean"),
        total_precip=("Precip (in)", "sum"),
    )

def typical_months(monthly):
    """
    averages each month across all years, giving 12 rows
    """
    return monthly.groupby("month").mean()


def print_city(name, data):
    """
    Prints the 12 typical months for one city
    """
    monthly = monthly_stats(data)
    print(f"\n{name}: Monthly Data from 2015 to 2025")
    print(typical_months(monthly).round(2).to_string())


def print_report(collection):
    """
    Prints the tables one city at a time
    """
    for city in collection:
        print_city(city.name, city.data)


#lets me test just this file
if __name__ == "__main__":
    data = organize(Path(__file__).parent / "data")
    for city_name, city_data in data.groupby("City"):
        print_city(city_name, city_data)