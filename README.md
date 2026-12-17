# EE-CPE-551-Final-Project-
Developing a python-based Weather data analysis and Forecast comparison system that processes publicly available weather data and generates underestimatable summaries and visualizations. 

 

# Project title
City Weather Analysis Project

# Project description, including project overview and functionalities

In the present, raw weather tables are difficult to read, which makes planning events or even traveling to places in the U.S. really hard because it's difficult to anticipate what the weather will be like. The program for our project loads eleven years (January 2015 - December 2025) of daily weather for six U.S. cities including New York City (Northeast), Los Angeles (West Coast), Chicago (Midwest), Houston (South), Phoenix (Southwest), and Seattle (Pacific Northwest), which checks for data and turns it into monthly numbers, charts, and recommendation of the best city and month for comfortable weather. Intended users are students, travelers, and anyone planning around temperature, rain, and wind. 

Our program does the following:
- Reads and validates the daily CSV files, including missing file, empty file, missing columns, blank cells, and bad dates. 
- Analyzes monthly numbers per city including average temperature, average high, average low, hottest and coldest day, average wind, rain per day, and total rain per month.
- The "Typical Month Table" is each calendar month averaged over all years, or 12 rows per city.
- It ranks the six cities for any month by temperature, rain, and wind.
- Line charts by month for all six cities (temperature, high, low, rain, wind)
- Recommends a comfort score from 0 to 100 for every city and month, from how close the temperature is to an ideal range, how little it rains and how light the wind is. The user can pick a month, change the preferences, for asking the month and asking the preferences to get the best cities and month.

# Data Sources

We decided to use synthetic data for the CSV files that were generated with AI assistance since most sources online were not very reliable for our project. They are not real measurements and were generated datasets from approximate long-term climate normals, such as typical monthly high/low temperature, precipitation and wind for each city, with random day to day variation. Months and cities look realistic but individual days, trends, and extreme events are simulated, and the results must not be treated as real weather history. 



# Project file/module structure

```
weather_project/
├── main.ipynb                 main program (Jupyter Notebook)
├── organize.py                read, check and combine the CSV files
├── monthly.py                 monthly calculations and printing
├── models.py                  classes CityWeather and WeatherCollection
├── recommend.py               comfort scores; ask_month, ask_preferences, find_best
├── plots.py                   line charts, 2025 bar charts, comfort heat map
├── generate_synthetic_data.py creates the synthetic CSV files (Option A)
├── fetch_real_data.py         downloads real data (Option B)
├── conftest.py                lets pytest import the modules
├── tests/test_weather.py      Pytest test cases
├── data/                      one daily CSV per city
├── output/                    charts saved by the notebook
├── requirements.txt
└── README.md
```


# Project dependencies/environments/libraries, and how to install them on Windows or Mac. For Jupyter Notebook, specify the kernel information
# How the project requirements (both Parts 1 and 2) and grading rubrics (on page 3) are met
# Step-by-step and detailed instructions on how to run the program on Windows or Mac.

# Group member names, emails, and Stevens IDs
Group Members: Abygail Seslowsky and Joaquin Santander
Emails: aseslows@stevens.edu and jsantand@stevens.edu
Stevens IDs: 20031305, 10479132

# Main contributions of each group member

Abygail Seslowsky:

Joaquin Santander: recommend.py, plots.py, Six CSV files of six cities, and README 
# Project Video - YouTube Unlisted Link:
