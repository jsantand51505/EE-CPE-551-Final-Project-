"""
This module draws all the charts that show the monthly weather for the six CSV files.

Project: City Weather Analysis

Author: Joaquin Santander

"""

import calendar
from pathlib import Path

import matplotlib.pyplot as plt

MONTH_ABBR = tuple(calendar.month_abbr[1:])   # This represents from January to December of the Calender year

# column -> (chart title, y-axis label)
COLUMN_LABELS = {
    "avg_temp": ("Monthly average temperature", "Temperature (F)"),
    "avg_high": ("Monthly average high temperature", "Temperature (F)"),
    "avg_low": ("Monthly average low temperature", "Temperature (F)"),
    "precip": ("Monthly precipitation (typical total)", "Rain / melted snow (inches)"),
    "wind": ("Monthly average wind speed", "Wind speed (mph)"),
} # The following above represents what will be in the chart, including the avg temp, avg high, avg low, percipitation, and wind speed.

# If a path was given, it would save the figure and return it. 
def _finish(fig, save_path):
    """Tighten the layout, save the figure if a path was given, and return it."""
    fig.tight_layout()
    if save_path is not None:
        path = Path(save_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
    return fig

# For each city, an an existing axes a line would be drawn based on the city and month. 
def _draw_lines(ax, typical, column, cities):
    """Draw one line per city for ``column`` on an existing axes."""
    for city in cities:
        part = typical[typical["city"] == city].sort_values("month")
        ax.plot(part["month"], part[column], marker="o", label=city)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_ABBR)
    ax.grid(alpha=0.3)

# This would return the list of cities to draw
def _check_inputs(typical, column, cities):
    """Validate the column and city list; return the list of cities to draw."""
    if column not in COLUMN_LABELS:
        raise ValueError(f"Unknown column '{column}'. Choose from {list(COLUMN_LABELS)}")
    if column not in typical.columns or typical[column].isna().all():
        raise ValueError(f"The data has no values for '{column}'")
    available = list(dict.fromkeys(typical["city"]))   # This would keep the original order
    chosen = list(cities) if cities is not None else available
    missing = [city for city in chosen if city not in available]
    if missing or not chosen:
        raise ValueError(f"Unknown or empty city list: {missing or chosen}")
    return chosen


def plot_typical(typical, column="avg_temp", cities=None, save_path=None):
    """Line chart of one measurement by month, one line per city.

    Args:
        typical: Table from ``recommend.typical_from_cities``.
        column: ``avg_temp``, ``avg_high``, ``avg_low``, ``precip`` or ``wind``.
        cities: List of cities to draw, or None for all of them.
        save_path: Optional PNG file path.

    Raises:
        ValueError: For an unknown column or city, or when there is no data.
    """
    chosen = _check_inputs(typical, column, cities)
    title, ylabel = COLUMN_LABELS[column]
    fig, ax = plt.subplots(figsize=(9, 5))
    _draw_lines(ax, typical, column, chosen)
    ax.set_title(f"{title} (all years combined)")
    ax.set_xlabel("Month")
    ax.set_ylabel(ylabel)
    ax.legend(ncol=3)
    return _finish(fig, save_path)


def plot_typical_panels(typical, save_path=None):
    """Five small charts (average, high, low, rain, wind) sharing one legend."""
    columns = [c for c in COLUMN_LABELS
               if c in typical.columns and typical[c].notna().any()]
    if not columns:
        raise ValueError("No plottable columns in the data")
    cities = list(dict.fromkeys(typical["city"]))
    fig, axes = plt.subplots(2, 3, figsize=(14, 7), sharex=True)
    flat = axes.flatten()
    for ax, column in zip(flat, columns):
        title, ylabel = COLUMN_LABELS[column]
        _draw_lines(ax, typical, column, cities)
        ax.set_title(title, fontsize=10)
        ax.set_ylabel(ylabel, fontsize=8)
    for ax in flat[len(columns):]:      # unused panels hold the shared legend
        ax.axis("off")
    handles, labels = flat[0].get_legend_handles_labels()
    flat[-1].legend(handles, labels, loc="center")
    return _finish(fig, save_path)


def plot_year_summary(summary, year=2025, save_path=None):
    """Bar charts of a year summary: average temperature, rain total and wind.

    Args:
        summary: Table from ``analysis.year_summary`` (one row per city).
        year: Year shown in the titles.
        save_path: Optional PNG file path.

    Raises:
        ValueError: If the summary is empty or has none of the expected columns.
    """
    panels = [("avg_temp", "Average temperature (F)"),
              ("precip_total", "Total rain (inches)"),
              ("avg_wind", "Average wind speed (mph)")]
    panels = [(c, t) for c, t in panels if c in summary.columns]
    if summary.empty or not panels:
        raise ValueError("The summary has no data to plot")
    fig, axes = plt.subplots(1, len(panels), figsize=(5 * len(panels), 4.5),
                             squeeze=False)
    for ax, (column, title) in zip(axes[0], panels):
        values = summary[column].sort_values(ascending=False)
        ax.bar(values.index, values.to_numpy())
        ax.set_title(f"{title} - {year}", fontsize=10)
        ax.tick_params(axis="x", rotation=40)
        ax.grid(axis="y", alpha=0.3)
        for position, value in enumerate(values.to_numpy()):
            ax.text(position, value, f"{value:.1f}", ha="center", va="bottom",
                    fontsize=8)
    return _finish(fig, save_path)


def plot_scores(scores, save_path=None):
    """Heat map of comfort scores: cities down the side, months across the top.

    Args:
        scores: Table from ``recommend.score_matrix`` (cities x months 1-12).
        save_path: Optional PNG file path.

    Raises:
        ValueError: If the table is empty.
    """
    if scores.empty:
        raise ValueError("No scores to plot")
    fig, ax = plt.subplots(figsize=(11, 4.5))
    image = ax.imshow(scores.to_numpy(), vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(len(scores.columns)))
    ax.set_xticklabels([calendar.month_abbr[int(m)] for m in scores.columns])
    ax.set_yticks(range(len(scores.index)))
    ax.set_yticklabels(scores.index)
    for row in range(scores.shape[0]):
        for col in range(scores.shape[1]):
            value = scores.iat[row, col]
            ax.text(col, row, f"{value:.0f}", ha="center", va="center", fontsize=9,
                    color="white" if value < 50 else "black")
    fig.colorbar(image, ax=ax, label="Comfort score (0-100, higher is better)")
    ax.set_title("Comfort score by city and month")
    return _finish(fig, save_path)


if __name__ == "__main__":
    print("plots.py is a library module; import it from main.ipynb.")
    print("Available charts:", [name for name in dir() if name.startswith("plot_")])
