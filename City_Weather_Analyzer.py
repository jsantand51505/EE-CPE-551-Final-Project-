# City Weather: Holds the daily record for one city
# Weather Analyzer: Analyzes the statistics, trends, and extreme-day detection for a city. 

from ast import If

import numpy as np
import pandas as pd

try:
    from utils import VARIABLES, make_threshold_checker
except ImportError:
    VARIABLES = ("tavg", "tmin", "tmax", "percip", "snow")

    def make_threshold_checker(threshold):
        """Return a predicate that identifies absolute z-scores at/above a threshold."""
        return lambda z: abs(z) >= threshold

class CityWeather:
    """Daily weather observations from a single city.

    Attributes:
        name (str): City name.
        frame (pandas.DataFrame): Observations indexed by date.
    """

    def __init__(self, name, frame):
        """Create a CityWeather object.

        Args:
            name: City name (non-empty string).
            frame: DataFrame with a ''date'' column plus weather variables.

        Raises:
            ValueError: If the name is empty or the frame has no ''date''
                column or no rows.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("City name must be a non-empty string")
        if "date" not in frame.columns:
            raise ValueError("frame needs a 'date' column")
        if frame.empty:
            raise ValueError(f"No observations supplied for {name}")

        data = frame.copy()
        data["date"] = pd.to_datetime(data["date"])
        data = data.sort_values("date").drop_duplicates("date")
        self.name = name.strip()
        self.frame = data.set_index("date")

    @property
    def variables(self):
        """List of weather variables that actually contain data."""
        return [v for v in VARIABLES
                if v in self.frame.columns and self.frame[v].notna().any()]

    def date_range(self):
            """Return  ``(first date, last date)`` as a tuple of Timestamps."""
            return self.frame.index.min(), self.frame.index.max()

    def series(self, variable):
           """Return one variable as a pandas Series indexed by date.
   
           Raises:
               ValueError: If the variable is not available for this city.
           """
           if variable not in self.variables:
               raise ValueError(
                   f"{self.name} has no data for '{variable}'. "
                   f"Available: {self.variables}")
           return self.frame[variable]
   
    def between(self, start, end):
        """Returns a new CityWeather limited to ``start``..``end`` (inclusive).
   
         Raises:
            ValueError: If no observations fall inside the range. 
        """
        subset = self.frame.loc[pd.Timestamp(start):pd.Timestamp(end)]
        if subset.empty:
            raise ValueError(f"{self.name} no data between {start} and {end}")
        return CityWeather(self.name, subset.reset_index())

    def __len__(self):
        """Number of daily observations."""
        return len(self.frame)

    def __str__(self):
           """Readable one-line summary."""
           first, last = self.date_range()
           return (f"{self.name}: {len(self)} days "
                   f"({first:%Y-%m-%d} to {last:%Y-%m-%d}), "
                   f"variables: {', '.join(self.variables)}")

    def __eq__(self, other): 
        """Two objects are equal if they hold the same city and data."""
        if not isinstance(other, CityWeather):
            return NotImplemented
        return self.name == other.name and self.frame.equals(other.frame)

    def __hash__(self):
            """Hash on the city name so objects can live in sets/dicts."""
            return hash(self.name)

    def _add_(self, other):
        """Merge the records of the same city (For example: Two different years).

        Where both objects have the same date, the left-hand value is kept.

        Raises:
            ValueError: If the two objects are for different cities.
        """
        if not isinstance(other, CityWeather):
            return NotImplemented
        if self.name != other.name:
            raise ValueError(
                f"Cannot combine different cities: {self.name} + {other.name}")
        combined = pd.concat([self.frame, other.frame])
        combined = combined[~combined.index.duplicated(keep="first")].sort_index()
        return CityWeather(self.name, combined.reset_index())

class WeatherAnalyzer:
    """Statistical Analysis of one city's weather (composition with CityWeather).

    Attributes:
        city (CityWeather): The data being analyzed. 
        z_threshold (float): z-score at which a day counts as extreme.
    """

    def __init__(self, city, z_threshold=2.0):
        """Create an analyzer.

        Args:
            city: A :class: `CityWeather` object.
            z_threshold: Positive z-score cutoff for extreme days.
        
        Raises:
            TypeError: If ``city`` is not a CityWeather.
            ValueError: If ``z_threshold`` is not positive.
        """
        if not isinstance(city, CityWeather):
            raise TypeError(f"city must be a CityWreather object")
        self.city = city
        self.z_threshold = z_threshold
        self._is_extreme = make_threshold_checker(z_threshold) # This is a closure

    def summary_stats(self, variable):
        """Return basic statistics for a variable as a dictionary.
    
        Keys: count, mean, median, std, min, max.
        """
        values = self.city.series(variable).dropna().to_numpy()
        if values.size == 0:
            raise ValueError(f"No valid '{variable}' values for {self.city.name}")
        return {
            "count": int(values.size),
            "mean": float(np.mean(values)),
            "median": float(np.median(values)),
            "std": float(np.std(values, ddof=1)) if values.size > 1 else 0.0,
            "min": float(np.min(values)),
            "max": float(np.max(values)),
        }
    def monthly_summary(self, variable):
        """Mean, min, and max for every calender month in the record."""
        series = self.city.series(variable)
        grouped = series.groupby(series.index.to_period("M"))
        return grouped.agg(["mean", "min", "max"])

    def seasonal_profile(self, variable):
        """Average value for each calender month (1-12) across all years."""
        series = self.city.series(variable)
        return series.groupby(series.index.month).mean()

    def trend_per_decade(self, variable):
        """This is the linear trend of the annual means, expressed per 10 years. 
        
        Raises: 
            ValueError: If fewer than 2 full years of data are available.
        """
        series = self.city.series(variable).dropna()
        annual = series.groupby(series.index.year).mean()
        if len(annual) < 2:
            raise ValueError(
                f"Need at least 2 different years to compute a trend "
                f"for {"self.city.name"}")
        slope, _ = np.polyfit(annual.index.to_numpy(dtype= float),
                              annual.to_numpy(), 1)
        return float(slope * 10)

    def anomalies(self, variable):
        """Z-score of each day relative to its calender month's mean/std."""
        series = self.city.series(variable)
        month = series.index.month
        mean = series.groupby(month).transform("mean")
        std = series.groupby(month).transform("std").replace (0, np.nan)
        return (series - mean) / std

    def find_extremes(self, variable):
        """List the unusually high or low days for a variable. 

        Returns:
            DataFrame with columns ``value``, ``z_score`` and ``kind``
            (``"high"`` or ``"low"``), indexed by date.
        """
        values = self.city.series(variable)
        z_scores = self.anomalies(variable)
        flags = z_scores.map(self._is_extreme).fillna(False).astype(bool)
        result = pd.DataFrame({"value": values[flags], "z_score": z_scores[flags]})
        result["kind"] = np.where(result["z_score"] > 0, "high", "low")
        return result    

    def heavy_rain_days(self, percentile=95):
        """Days whose precipitation is in the top ``percentile`` of wet days.

        Raises:
            valueError: If the percentile is not in (0, 100) or there are no rainy days.
        """
        if not 0 < percentile < 100:
            raise ValueError("Percentile must be between 0 and 100")
        rain = self.city.series("percip").dropna()
        wet = rain[rain > 0]
        if wet.empty:
            raise ValueError(f"No rainy days recorded for {self.city.name}")
        cutoff = np.percentile(wet.to_numpy(), percentile)
        return rain [rain >= cutoff]

    def __str__(self):
        """Readable description of the analyzer."""
        return f"Weather_Analyzer(city={self.city.name}, z>={self.z_threshold}"

if __name__ == "__main__":
    rng = np.random.default_rng(42)
    demo = pd.DataFrame({
        "date": pd.date_range("2024-01-01", periods=60),
        "tavg": rng.normal(loc=35, scale=8, size=60),
        "percip": rng.exponential(scale=0.2, size=60),
    })
    analyzer = WeatherAnalyzer(CityWeather("Demo City", demo))
    print(analyzer.city)
    print(analyzer.summary_stats("tavg"))
