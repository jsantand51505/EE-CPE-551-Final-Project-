"""
This module suggests the best city and month and gives recommendations for weather and temperature based on what the user inputs. 

Author: Joaquin Santander

Project: City Weather Analysis


"""


import calendar

import pandas as pd


# These are the default preferences for the recommendations.
DEFAULT_PREFERENCES = {
    "ideal_low": 60.0,       # deg F - Below this temperature would mean that the weather is too cold. 
    "ideal_high": 78.0,      # deg F - Above this temperature would mean that the weather is too hot. 
    "max_rain": 4.0,         # This represents inches per month at which the rain score hits zero
    "max_wind": 20.0,        # The wind score would hit zero at this mph. 
    "weights": (0.6, 0.25, 0.15),   # importance of (temperature, rain, wind)
}

# This represents the degrees outside the ideal range at which the temperature score reaches zero.
TEMPERATURE_TOLERANCE = 20.0

# Month name or abbreviation -> number (dict comprehensions).
MONTH_LOOKUP = {name.lower(): number
                for number, name in enumerate(calendar.month_name) if name}
MONTH_LOOKUP.update({abbr.lower(): number
                     for number, abbr in enumerate(calendar.month_abbr) if abbr})


def typical_from_cities(cities):
    """Build the "typical month" table from CityWeather objects.

    For every city and calendar month, the monthly values are averaged across all
    years (so ``precip`` is the usual rainfall total for that month).

    Args:
        cities: Dictionary ``{city name: CityWeather}``.

    Returns:
        DataFrame with columns ``city``, ``month``, ``avg_temp``, ``avg_high``,
        ``avg_low``, ``precip`` and ``wind`` (columns a city lacks are NaN).

    Raises:
        ValueError: If ``cities`` is empty.
    """
    if not cities:
        raise ValueError("No cities supplied")
    rows = []
    for city in cities:
        monthly = city.monthly()
        typical = monthly.groupby(level="month").mean()
        for month, values in typical.iterrows():
            rows.append({"city": city.name, "month": int(month), **values.to_dict()})
    frame = pd.DataFrame(rows).rename(
        columns={
            "high_temp": "avg_high",
            "low_temp": "avg_low",
            "total_precip": "precip",
            "avg_wind": "wind",
        }
    )
    for column in ("avg_temp", "avg_high", "avg_low", "precip", "wind"):
        if column not in frame.columns:
            frame[column] = float("nan")
    return frame

# When the user enters a month name or a number, it becomes a month number.  
def parse_month(text):
    """Turn user text such as ``"7"``, ``"jul"`` or ``"July"`` into a month number.

    Args:
        text: What the user typed (or a number).

    Returns:
        Integer from 1 to 12.

    Raises:
        ValueError: If the text is not a valid month.
    """
    cleaned = str(text).strip().lower()
    if cleaned.isdigit():
        number = int(cleaned)
        if 1 <= number <= 12:
            return number
    elif cleaned in MONTH_LOOKUP:
        return MONTH_LOOKUP[cleaned]
    raise ValueError(f"'{text}' is not a month. Use 1-12 or a name like 'July'.")


def ask_month(input_func=input, default=None):
    """Ask the user which month they plan to travel in.

    The user gets three tries for which month they plan to travel in. If no keyboard input is available the default month is returned instead. 


    Args:
        input_func: Function used to read the answer (replaceable for testing).
        default: Month (1-12 or name) to fall back on, or None for no fallback.

    Returns:
        The month number is from 1 to 12.

    Raises:
        ValueError: If every try was invalid and there is no default.
        RuntimeError: If input is unavailable and there is no default.
    """
    for _ in range(3):
        try:
            answer = input_func("Which month? (1-12 or a name, e.g. July): ")
        except (EOFError, RuntimeError):      # no interactive input available
            if default is None:
                raise RuntimeError("No input available and no default month given")
            return parse_month(default)
        try:
            return parse_month(answer)
        except ValueError as error:
            print(error)
    if default is None:
        raise ValueError("No valid month entered after 3 tries")
    return parse_month(default)


def _ask_number(prompt, default, input_func):
    """Ask for one number; blank, invalid or unavailable input keeps ``default``."""
    try:
        answer = input_func(f"{prompt} [{default}]: ").strip()
    except (EOFError, RuntimeError):
        return default
    if not answer:
        return default
    try:
        return float(answer)
    except ValueError:
        print(f"'{answer}' is not a number - keeping {default}")
        return default


def validate_preferences(preferences=None):
    """Fill in defaults and check that the preferences make sense.

    Args:
        preferences: Dictionary with any of the keys in ``DEFAULT_PREFERENCES``.

    Returns:
        A new, complete preferences dictionary.

    Raises:
        ValueError: For unknown keys, an impossible temperature range, a
            non-positive rain or wind limit, or bad weights.
    """
    merged = dict(DEFAULT_PREFERENCES)
    custom = dict(preferences or {})
    unknown = set(custom) - set(merged)
    if unknown:
        raise ValueError(f"Unknown preference(s): {sorted(unknown)}")
    merged.update(custom)

    if merged["ideal_low"] >= merged["ideal_high"]:
        raise ValueError("ideal_low must be smaller than ideal_high")
    if merged["max_rain"] <= 0 or merged["max_wind"] <= 0:
        raise ValueError("max_rain and max_wind must be positive")
    weights = tuple(merged["weights"])
    if len(weights) != 3 or min(weights) < 0 or sum(weights) <= 0:
        raise ValueError("weights must be three non-negative numbers (not all zero)")
    merged["weights"] = weights
    return merged


def ask_preferences(input_func=input):
    """Ask the user for their comfort preferences (press Enter to keep a default).

    Returns:
        A validated preferences dictionary.
    """
    defaults = DEFAULT_PREFERENCES
    custom = {
        "ideal_low": _ask_number("Coolest comfortable temperature (F)",
                                 defaults["ideal_low"], input_func),
        "ideal_high": _ask_number("Warmest comfortable temperature (F)",
                                  defaults["ideal_high"], input_func),
        "max_rain": _ask_number("Most rain you will accept (inches/month)",
                                defaults["max_rain"], input_func),
        "max_wind": _ask_number("Strongest wind you will accept (mph)",
                                defaults["max_wind"], input_func),
    }
    try:
        return validate_preferences(custom)
    except ValueError as error:
        print(f"{error} - using the default preferences instead")
        return validate_preferences()


def comfort_score(avg_temp, precip, wind, preferences):
    """Comfort score from 0 (miserable) to 100 (ideal) for one city and month.

    Missing values (NaN) are skipped and the remaining weights are rescaled.

    Args:
        avg_temp: Typical average temperature in F.
        precip: Typical monthly precipitation in inches.
        wind: Typical wind speed in mph.
        preferences: A validated preferences dictionary.

    Raises:
        ValueError: If all three values are missing.
    """
    weight_temp, weight_rain, weight_wind = preferences["weights"]
    parts = []   # (weight, score between 0 and 1)
    if not pd.isna(avg_temp):
        distance = max(preferences["ideal_low"] - avg_temp,
                       avg_temp - preferences["ideal_high"], 0.0)
        parts.append((weight_temp, max(0.0, 1 - distance / TEMPERATURE_TOLERANCE)))
    if not pd.isna(precip):
        parts.append((weight_rain, max(0.0, 1 - precip / preferences["max_rain"])))
    if not pd.isna(wind):
        parts.append((weight_wind, max(0.0, 1 - wind / preferences["max_wind"])))
    if not parts:
        raise ValueError("Need at least one of temperature, rain or wind")
    total_weight = sum(weight for weight, _ in parts)
    if total_weight == 0:
        raise ValueError("The weights of the available measurements are all zero")
    return 100 * sum(weight * score for weight, score in parts) / total_weight


def score_all(typical, preferences=None):
    """Score every (city, month) row of the typical table.

    Args:
        typical: Table from :func:`typical_from_cities`.
        preferences: Preferences dictionary or None for the defaults.

    Returns:
        Copy of ``typical`` with an added ``score`` column.

    Raises:
        ValueError: If required columns are missing or the table is empty.
    """
    needed = {"city", "month", "avg_temp", "precip", "wind"}
    if typical.empty or not needed <= set(typical.columns):
        raise ValueError(f"typical table needs columns {sorted(needed)}")
    prefs = validate_preferences(preferences)
    scored = typical.copy()
    scored["score"] = [comfort_score(row.avg_temp, row.precip, row.wind, prefs)
                       for row in scored.itertuples()]
    return scored


def score_matrix(typical, preferences=None):
    """Scores as a table: one row per city, one column per month (1-12)."""
    scored = score_all(typical, preferences)
    return scored.pivot(index="city", columns="month", values="score")


def find_best(typical, month=None, preferences=None, top=3):
    """Find the best city and month for comfortable weather.

    * With ``month`` given, the cities are ranked for that month.
    * Without it, the best (city, month) combinations overall are returned.

    Args:
        typical: Table from :func:`typical_from_cities`.
        month: Month number or name, or None to search every month.
        preferences: Preferences dictionary or None for the defaults.
        top: How many rows to return.

    Returns:
        DataFrame sorted from best to worst with columns ``city``, ``month``,
        ``month_name``, ``score``, ``avg_temp``, ``precip`` and ``wind``.

    Raises:
        ValueError: If ``month`` is invalid, ``top`` is not positive, or no data
            exists for the requested month.
    """
    if not isinstance(top, int) or top < 1:
        raise ValueError("top must be a positive integer")
    scored = score_all(typical, preferences)
    if month is not None:
        month = parse_month(month)
        scored = scored[scored["month"] == month]
        if scored.empty:
            raise ValueError(f"No data for month {month}")
    scored = scored.assign(month_name=scored["month"].map(lambda m: calendar.month_name[m]))
    ranked = scored.sort_values("score", ascending=False).head(top)
    columns = ["city", "month", "month_name", "score", "avg_temp", "precip", "wind"]
    return ranked[columns].reset_index(drop=True)


def iter_best_months(typical, preferences=None):
    """Generator: yield each city's single best month, one city at a time.

    Yields:
        Tuples ``(city, month_name, score)``.
    """
    scored = score_all(typical, preferences)
    for city, group in scored.groupby("city"):
        best = group.loc[group["score"].idxmax()]
        yield city, calendar.month_name[int(best["month"])], float(best["score"])


def describe_choice(row):
    """One readable sentence for a row returned by :func:`find_best`."""
    return (f"{row['city']} in {row['month_name']}: comfort score {row['score']:.0f}/100 "
            f"(about {row['avg_temp']:.0f} F, {row['precip']:.1f} in of rain, "
            f"{row['wind']:.1f} mph wind)")


if __name__ == "__main__":
    # Tiny self-test with two made-up cities (not real weather).
    demo = pd.DataFrame({
        "city": ["Mild City"] * 2 + ["Hot City"] * 2,
        "month": [4, 7, 4, 7],
        "avg_temp": [68.0, 92.0, 85.0, 103.0],
        "precip": [2.0, 1.0, 0.2, 0.5],
        "wind": [8.0, 6.0, 7.0, 7.0],
    })
    print(find_best(demo, top=2).to_string(index=False))
    print(describe_choice(find_best(demo, top=1).iloc[0]))
