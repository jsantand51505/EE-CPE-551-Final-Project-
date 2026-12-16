"""
This file organizes the data and functions into classes for easy use

Project: City Weather Analysis
Author: Abygail Seslowsky
"""

from pathlib import Path #used to find files
from monthly import monthly_stats, typical_months #the math from other files
from organize import load_city_csv #loads and checks one city's file


class CityWeather:
    """
    Holds the weather data for one city
    """

    def __init__(self, data):
        #a set removes repeats, so there should only be one city name
        cities = set(data["City"])
        if len(cities) != 1:
            raise ValueError("Data must contain exactly one city")
        self.name = cities.pop()
        self.data = data

    def monthly(self):
        """
        Numbers for every month of every year
        """
        return monthly_stats(self.data)

    def typical(self):
        """
        Numbers for the 12 typical months
        """
        return typical_months(self.monthly())

    def __len__(self):
        """
        The number of days of data
        """
        return len(self.data)

    def __str__(self):
        """
        What shows up when a city is printed
        """
        first, last = self.data["Date"].min(), self.data["Date"].max()
        return f"{self.name}: {len(self)} days, {first:%Y-%m-%d} to {last:%Y-%m-%d}"


class WeatherCollection:
    """
    Holds all of the cities together
    """

    def __init__(self, cities):
        #dictionary to look up a city by its name
        self.cities = {}
        for city in cities:
            if city.name in self.cities:
                raise ValueError(f"Duplicate city: {city.name}")
            self.cities[city.name] = city

    def compare(self, month, metric="avg_temp"):
        """
        Ranks the cities from highest to lowest for one month
        """
        if month not in range(1, 13):
            raise ValueError("Month must be a whole number from 1 to 12")
        values = []
        for name, city in self.cities.items():
            table = city.typical()
            if metric not in table.columns:
                raise ValueError(f"Unknown metric: {metric}")
            if month not in table.index:
                raise ValueError(f"{name} has no data for month {month}")
            values.append((name, round(float(table.loc[month, metric]), 2)))
        #lambda tells it to sort by the number, not the name
        return sorted(values, key=lambda pair: pair[1], reverse=True)

    def __getitem__(self, name):
        #allows collection["city"]
        if name not in self.cities:
            raise KeyError(f"Unknown city: {name}")
        return self.cities[name]

    def __iter__(self):
        #looping through the cities
        return iter(self.cities.values())

    def __len__(self):
        #the number of cities
        return len(self.cities)

    def __str__(self):
        #prints each city on its own line
        return "\n".join(str(city) for city in self)


def load_city(path):
    """
    Makes a city from its csv file
    """
    return CityWeather(load_city_csv(path))


def load_collection(folder):
    """
    Loads every csv file in a folder into one collection
    """
    paths = sorted(Path(folder).glob("*.csv"))
    if not paths:
        raise FileNotFoundError(f"No CSV files found in: {folder}")
    return WeatherCollection(load_city(path) for path in paths)