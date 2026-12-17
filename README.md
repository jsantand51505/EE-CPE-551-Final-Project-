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


- READEME. md                        # Describes the entire project and program
- chicago.csv                        # City dataset for Midwest
- houston.csv                        # City dataset for the South
- los_angeles.csv                    # City dataset for the West Coast
- finalmain.ipynb                    # This is where our main program runs
- models.py                          # Groups the data by city and ranks cities
- monthly.py                         # Monthly calculations and printing
- monthly_summary_2015_2025.csv      # Gives a monthly summary of the temperatures in all six cities
- new_york_city.csv                  # City dataset for the Northeast
- organize.py                        # Reads, checks, and combines the CSV's 
- phoenix.csv                        # City dataset for the Southwest
- plots.py                           # Draws the line charts by month
- recommend.py                       # Suggests the best city and month
- seattle.csv                        # City dataset for the Pacific Northwest
- summary_2025.csv                   # Gives a summary for the temperatures in 2025




# Project dependencies/environments/libraries, and how to install them on Windows or Mac. For Jupyter Notebook, specify the kernel information
VSCode: Python 3.14
Jupyter: Python3 (ipykernel) (python3)
Libraries: pandas, matplotlib, and ipykernel/jupyter

How to install on Mac:
brew install python
python3 -m pip install pandas matplotlib ipykernel

How to install on Windows:
python -m pip install pandas matplotlib ipykernel

# How the project requirements (both Parts 1 and 2) and grading rubrics (on page 3) are met
For part 1, CSV loading and validation occur in organize.py. It checks that files exist and are not empty, verifying required columns such as date, city, max temp, min temp, precipitation, and wind speed. It checks for missing values, dates, and combines/softs the weather data. It also has the monthly and typical stats in monthly.py. It calculates monthly averages, highs, lows, wind, and precipitation, averages it across years into 12 typical months and prints city tables.

For part 2, we have classes and collection in models.py. It uses CityWeather and WeatherCollection to store city data, access individual cities, compares cities by month/other metrics, and loads CSV collections. It also creates charts in plots.py. It creates typical monthly line charts, a multi-panel chart, a 2025 summary bar chart, and a comfort score heatmap, saving images to output/. We also have recommendations in recommend.py. That builds typical city tables, validates months and comfort preferences, scores city-month pairs from 0 to 100, and finds the best matches. We finally have the main notebook, named finalmain.ipynm. This runs the full workflow from loading data to printing tables, making charts, and showing recommendations.

For the grading rubric, we had an organized structure and modularity, splitting the code cleanly across modules and the main notebook. We also have validation and error handling, where we check inputs and raise clear errors or falling back to defaults when needed. 

# Step-by-step and detailed instructions on how to run the program on Windows or Mac.
For Mac:
Open terminal and go to project folder - in my case:
cd "/Users/abygailseslowsky/Desktop/551 Final Project"

Then go to VSCode and open finalmain.ipynb.
On the top, click select kernel and choose Python 3 (ipykernel)
Restart the kernel and run the cells from top to bottom
Check output/ for the saved chart images.

(More Detailed Explanation)
1. Open the Terminal app (press Cmd+Space, type "Terminal", press Enter).
2. Go to the project folder. Type `cd`, a space, and the folder path in quotes, then press Enter.
   Example from our computer: `cd "/Users/abygailseslowsky/Desktop/551 Final Project"`.
   Check that you are in the right place by typing `ls`. You should see `main.ipynb`,
   `models.py`, `data` and `requirements.txt`.
3. Create a virtual environment: `python3 -m venv .venv`
4. Activate it: `source .venv/bin/activate`. The word `(.venv)` appears at the start of the line.
5. Install the libraries: `pip install -r requirements.txt` (this takes a minute or two).
6. Register the Jupyter kernel: `python -m ipykernel install --user --name weather-551 --display-name "Python 3.13 (weather-551)"`
7. Open the project in VS Code: type `code .` and press Enter. (If that does not work, open VS Code
   and choose File -> Open Folder, then select the project folder.)
8. In the VS Code file list on the left, click `main.ipynb`.
9. At the top right of the notebook, click Select Kernel, choose Python Environments, and
   pick .venv (or Python 3.14 (weather-551)). If you are only offered "Python 3 (ipykernel)",
   choose that one.
10. Click Restart in the notebook toolbar, then click Run All. (Or run each cell from top
    to bottom with Shift+Enter, starting with the first code cell, which has the imports.)
11. Wait about 30-60 seconds. A green check mark appears next to each finished cell.

For Windows:
The process is the same, but to go to the project folder, write:
cd "C:\path\to\551 Final Project"

(More Detailed Explanation)
1. Open PowerShell (press the Windows key, type "PowerShell", press Enter).
2. Go to the project folder: `cd "C:\path\to\551 Final Project"` (replace the path with where
   the folder is, for example `cd "C:\Users\YourName\Desktop\551 Final Project"`).
   Type `dir` to check that you see `main.ipynb`, `models.py`, `data` and `requirements.txt`.
3. Create a virtual environment: `py -3.14 -m venv .venv`
4. Activate it: `.venv\Scripts\activate`. If PowerShell blocks this, run
   `Set-ExecutionPolicy -Scope Process RemoteSigned` and try again.
5. Install the libraries: `pip install -r requirements.txt`
6. Register the Jupyter kernel: `python -m ipykernel install --user --name weather-551 --display-name "Python 3.14 (weather-551)"`
7. Open the project in VS Code: type `code .` and press Enter (or File -> Open Folder).
8. Steps 8-11 are the same as on Mac: open `main.ipynb`, click Select Kernel and choose the
   `.venv` environment, click Restart, then Run All

# Group member names, emails, and Stevens IDs
Group Members: Abygail Seslowsky and Joaquin Santander
Emails: aseslows@stevens.edu and jsantand@stevens.edu
Stevens IDs: 20031305, 10479132

# Main contributions of each group member

Abygail Seslowsky: models.py, monthly.py, organize.py, README

Joaquin Santander: recommend.py, plots.py, finalmain.ipynb, Six CSV files of six cities, and README 
# Project Video - YouTube Unlisted Link:
https://youtu.be/BTL_bG5rWco 
