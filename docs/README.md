# Global Seismic Trends

An interactive Streamlit dashboard for exploring global earthquake activity. It
shows earthquake locations, yearly counts, magnitude distributions, depth
categories, and tsunami totals.

## Requirements

- Python 3.10 or newer
- Optional: MySQL if you want the dashboard to read from a database

## Setup

From the project root:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements\requirements.txt
```

The dashboard can run from the included cleaned CSV without a database. To use
MySQL, create a `.env` file in the project root:

```text
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=global_seismic_trends
```

Do not commit `.env`. It is excluded by `.gitignore`.

## Run the dashboard

```powershell
streamlit run dashboard\app.py
```

The dashboard opens in a browser at the local Streamlit URL.

## Refresh the data

Fetch the latest five years of earthquake data from the USGS API, then clean it:

```powershell
python scripts\fetch_data.py
python scripts\clean_data.py
```

The raw download is intentionally excluded from Git because it is large. The
dashboard uses `data\cleaned_earthquakes.csv` when MySQL is unavailable.

## Project structure

```text
dashboard/      Streamlit application
data/           Cleaned local dataset
scripts/        Data download, cleaning, and database loading scripts
sql/            SQL queries
requirements/   Python dependencies
```

## Data source

Earthquake records are retrieved from the USGS Earthquake Catalog API:
https://earthquake.usgs.gov/fdsnws/event/1/
