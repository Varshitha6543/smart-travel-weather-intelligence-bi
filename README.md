# Smart Travel Weather Intelligence Dashboard

## Student

**Varshitha Pamchetti**

---

## Project Overview

The Smart Travel Weather Intelligence Dashboard is an end-to-end Business Intelligence project designed to analyse current weather conditions across selected European travel destinations.

The project collects weather data from the OpenWeather API, processes and transforms the data using Python and Pandas, stores the cleaned information in PostgreSQL, performs analytical exploration in Jupyter Notebook, and presents the results through an interactive Power BI dashboard.

The final dashboard helps users compare destinations based on temperature, humidity, wind speed, precipitation, weather conditions, comfort score, travel recommendation, and weather risk.

---

## Business Problem

Travellers often need to compare weather conditions across several destinations before making travel decisions.

Raw weather data contains many technical measurements, but it does not directly explain:

* Which destination currently has the most comfortable weather
* Which cities are suitable for outdoor activities
* Which destinations have higher weather-related risk
* How temperature, humidity, wind, and precipitation differ by city
* Which destination should be prioritised for travel

This project converts raw weather observations into structured travel insights and recommendations.

The dashboard supports users by providing:

* A consolidated view of weather across European destinations
* Destination-level weather comparisons
* A project-specific Travel Weather Comfort Score
* Outdoor-friendly destination identification
* Weather-risk categorisation
* Travel recommendation categories
* Interactive filtering by city, country, date, recommendation, and risk

---

## Data Source

The project uses the **OpenWeather API**.

The API provides current weather observations for selected destinations, including:

* City name
* Country code
* Latitude
* Longitude
* Weather condition
* Weather description
* Temperature
* Feels-like temperature
* Minimum temperature
* Maximum temperature
* Humidity
* Atmospheric pressure
* Wind speed
* Wind direction
* Cloud coverage
* Visibility
* Precipitation
* Sunrise time
* Sunset time
* Observation timestamp

The API key is stored securely in a local `.env` file and is not included in the public GitHub repository.

---

## Selected Destinations

The project focuses on selected European travel destinations.

The exact list depends on the configuration used in the extraction script. Example destinations may include:

* Munich
* Berlin
* Paris
* Amsterdam
* Milan
* Vienna
* Madrid
* Barcelona
* Rome
* Prague

Additional destinations can be added by updating the city configuration in the extraction script.

---

## Tools and Technologies

The following tools and technologies are used:

* Python
* Pandas
* Requests
* OpenWeather API
* PostgreSQL
* pgAdmin 4
* SQLAlchemy
* Psycopg2
* VS Code
* Jupyter Notebook
* Power BI Desktop
* Windows Task Scheduler
* Git
* GitHub

---

## ETL Architecture

The project follows an Extract, Transform, Load, Analyse, Visualise, and Automate workflow.

### 1. Extract

The extraction script sends requests to the OpenWeather API for each configured destination.

The API response is saved in raw formats such as:

* JSON
* CSV

The raw files preserve the original weather observations for traceability and future reprocessing.

### 2. Transform

The cleaning script processes the raw weather data using Pandas.

The transformation stage includes:

* Standardising column names
* Converting numeric columns
* Converting date and time fields
* Handling missing values
* Removing duplicate records
* Standardising city and country information
* Calculating precipitation values
* Creating snapshot-date fields
* Calculating the Travel Weather Comfort Score
* Creating travel recommendations
* Creating weather-risk categories
* Creating outdoor-friendly indicators

### 3. Load

The processed data is loaded into PostgreSQL.

The loader:

* Inserts destination records
* Inserts weather measurements
* Inserts travel recommendation summaries
* Updates existing records where required
* Prevents unnecessary duplication
* Preserves relationships using destination keys

### 4. Analyse

A Jupyter Notebook connects to the processed data and performs:

* Data-quality checks
* Descriptive statistics
* Destination comparison
* Temperature analysis
* Humidity analysis
* Wind-speed analysis
* Precipitation analysis
* Comfort-score analysis
* Travel recommendation analysis
* Weather-risk analysis

### 5. Visualise

Power BI connects to PostgreSQL and presents the results through three interactive dashboard pages.

### 6. Automate

Windows Task Scheduler runs the complete pipeline automatically using a batch file.

---

## ETL Process Flow

```text
OpenWeather API
        ↓
Python Extraction Script
        ↓
Raw JSON and CSV Files
        ↓
Pandas Cleaning and Transformation
        ↓
Comfort Score and Recommendation Logic
        ↓
PostgreSQL Database
        ↓
Jupyter Notebook Analysis
        ↓
Power BI Dashboard
        ↓
Travel Weather Decision Support
```

Automation is handled through:

```text
Windows Task Scheduler
        ↓
run_pipeline.bat
        ↓
scripts/run_pipeline.py
```

---

## PostgreSQL Schema

The PostgreSQL database contains three main tables.

### `destination_dimension`

This table stores descriptive information about each destination.

Main fields may include:

* `destination_key`
* `source_city_id`
* `city_name`
* `country_code`
* `country_name`
* `latitude`
* `longitude`
* `timezone`
* `last_updated`

### `weather_measurements`

This table stores detailed weather observations.

Main fields may include:

* `measurement_key`
* `destination_key`
* `weather_condition`
* `weather_description`
* `temperature_c`
* `feels_like_c`
* `minimum_temperature_c`
* `maximum_temperature_c`
* `humidity`
* `pressure_hpa`
* `wind_speed`
* `wind_direction`
* `cloud_coverage`
* `visibility`
* `precipitation`
* `observation_time_utc`
* `snapshot_date`
* `collected_at`

### `travel_recommendation_summary`

This table stores the calculated travel recommendation indicators.

Main fields may include:

* `recommendation_key`
* `destination_key`
* `comfort_score`
* `travel_recommendation`
* `weather_risk`
* `outdoor_friendly`
* `snapshot_date`
* `created_at`

---

## Database Relationships

The Power BI model uses the following relationships:

```text
destination_dimension[destination_key]
1 → *
weather_measurements[destination_key]
```

```text
destination_dimension[destination_key]
1 → *
travel_recommendation_summary[destination_key]
```

The relationships use:

* One-to-many cardinality
* Single cross-filter direction
* Active relationships

A direct relationship between `weather_measurements` and `travel_recommendation_summary` is not required because both tables connect through `destination_dimension`.

---

## Travel Weather Comfort Score Methodology

The Travel Weather Comfort Score is a project-specific Business Intelligence indicator created to compare destination weather conditions.

The score considers selected factors such as:

* Temperature
* Humidity
* Wind speed
* Precipitation
* Weather condition
* Cloud coverage
* Visibility

A destination receives a higher comfort score when the weather is closer to the project’s preferred travel conditions.

For example:

* Comfortable temperatures improve the score
* Moderate humidity supports the score
* Low precipitation improves the score
* Extremely strong wind reduces the score
* Severe or unfavourable weather conditions reduce the score

The final score is used to create:

* Destination comfort rankings
* Outdoor-friendly indicators
* Travel recommendation categories
* Weather-risk categories

### Important Methodology Statement

**The Travel Weather Comfort Score is a project-specific BI recommendation indicator. It is not an official weather warning, guarantee of travel safety, or substitute for official meteorological guidance.**

Users should always consult official weather authorities and travel advisories before making travel decisions.

---

## Recommendation Categories

The project assigns travel recommendations based on the calculated comfort score and weather conditions.

Example categories may include:

* Highly Recommended
* Recommended
* Travel with Caution
* Not Recommended

The exact category names depend on the rules used in the cleaning and transformation script.

---

## Weather-Risk Categories

Destinations are grouped into weather-risk levels such as:

* Low
* Moderate
* High

The risk category may consider:

* Heavy precipitation
* Extreme temperature
* Strong wind
* Poor visibility
* Unfavourable weather conditions

These categories are analytical labels created for this academic project.

---

## Main Business KPIs

The dashboard includes the following KPIs:

* Total Destinations
* Average Temperature
* Average Humidity
* Average Comfort Score
* Outdoor-Friendly Destinations
* Best Comfort Score
* Low-Risk Destinations
* High-Risk Destinations
* Average Wind Speed
* Average Precipitation

---

## Dashboard Pages

### 1. European Travel Weather Overview

This page provides a high-level overview of current weather conditions across the selected destinations.

It includes:

* Total Destinations
* Average Temperature
* Average Humidity
* Average Comfort Score
* Outdoor-Friendly Destinations
* Destination map
* Comfort-score ranking
* Travel recommendation distribution
* Snapshot-date slicer

![European Travel Weather Overview](images/01_travel_weather_overview.png)

---

### 2. European Destination Weather Comparison

This page compares major weather measurements across destinations.

It includes:

* Temperature by city
* Humidity by city
* Wind speed by city
* Precipitation by city
* Destination comparison table
* City slicer
* Weather-condition slicer

The detailed table includes:

* City
* Weather condition
* Temperature
* Comfort score
* Travel recommendation
* Weather risk

![European Destination Weather Comparison](images/02_destination_comparison.png)

---

### 3. Travel Recommendation Decision Support

This page presents destination rankings and recommendation insights.

It includes:

* Best Comfort Score
* Outdoor-Friendly Destinations
* Low-Risk Destinations
* High-Risk Destinations
* Ranked comfort-score chart
* Weather-risk distribution
* Recommendation table
* Weather-risk slicer
* Travel-recommendation slicer
* Country slicer

![Travel Recommendation Decision Support](images/03_travel_recommendation.png)

---

## Project Structure

```text
smart-travel-weather-intelligence
│
├── dashboard
│   └── varshitha_smart_travel_weather_dashboard.pbix
│
├── data
│   ├── raw
│   │   ├── weather_latest.csv
│   │   └── weather_raw_YYYYMMDD_HHMMSS.json
│   │
│   └── processed
│       └── cleaned_travel_weather.csv
│
├── images
│   ├── 01_travel_weather_overview.png
│   ├── 02_destination_comparison.png
│   └── 03_travel_recommendation.png
│
├── logs
│
├── notebooks
│   └── travel_weather_analysis.ipynb
│
├── scripts
│   ├── test_openweather_api.py
│   ├── extract_weather.py
│   ├── clean_weather.py
│   ├── load_to_postgresql.py
│   ├── verify_database.py
│   └── run_pipeline.py
│
├── slides
│   └── varshitha_travel_weather_architecture.pptx
│
├── sql
│   └── create_database.sql
│
├── .env
├── .gitignore
├── README.md
├── requirements.txt
└── run_pipeline.bat
```

Some filenames may differ slightly depending on the final project structure.

---

## Setup and Installation

### 1. Clone or download the project

Clone the GitHub repository:

```bash
git clone https://github.com/USERNAME/smart-travel-weather-intelligence.git
```

Move into the project folder:

```bash
cd smart-travel-weather-intelligence
```

Alternatively, download the repository as a ZIP file and extract it.

---

### 2. Open the project in VS Code

Open VS Code and select:

```text
File → Open Folder
```

Choose the main project folder.

---

### 3. Create a virtual environment

Open the VS Code terminal and run:

```bash
python -m venv .venv
```

---

### 4. Activate the virtual environment

For PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

---

### 5. Install the required packages

Run:

```bash
python -m pip install -r requirements.txt
```

The required packages may include:

```text
pandas
requests
python-dotenv
sqlalchemy
psycopg2-binary
jupyter
matplotlib
```

---

## Environment Configuration

Create a file named:

```text
.env
```

inside the main project folder.

Add the following configuration:

```env
OPENWEATHER_API_KEY=your_openweather_api_key

DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=travel_weather_bi
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
```

Replace the placeholder values with the correct credentials.

Do not upload the `.env` file to GitHub.

---

## Database Setup

### 1. Open pgAdmin 4

Connect to the local PostgreSQL server.

### 2. Create the database

Create a database such as:

```text
travel_weather_bi
```

### 3. Run the SQL setup file

Open and execute:

```text
sql/create_database.sql
```

This should create:

* `destination_dimension`
* `weather_measurements`
* `travel_recommendation_summary`

---

## How to Run the Project

### 1. Test the OpenWeather API

```bash
python scripts/test_openweather_api.py
```

A successful test should confirm that the API key works and that weather data is returned.

---

### 2. Extract weather data

```bash
python scripts/extract_weather.py
```

The script saves raw weather data inside:

```text
data/raw/
```

---

### 3. Clean and transform the data

```bash
python scripts/clean_weather.py
```

The processed file is saved inside:

```text
data/processed/
```

---

### 4. Load the data into PostgreSQL

```bash
python scripts/load_to_postgresql.py
```

Expected output should confirm:

* PostgreSQL connection successful
* Destination dimension loaded
* Weather measurements loaded
* Travel recommendation summary loaded

---

### 5. Verify the database

```bash
python scripts/verify_database.py
```

The script should display the row counts and sample records from the active tables.

---

### 6. Run the complete pipeline

```bash
python scripts/run_pipeline.py
```

Alternatively, run:

```powershell
.\run_pipeline.bat
```

The complete pipeline runs:

1. Weather extraction
2. Data cleaning
3. Comfort-score calculation
4. PostgreSQL loading
5. Pipeline logging

---

### 7. Open the Jupyter Notebook

Open:

```text
notebooks/travel_weather_analysis.ipynb
```

Select the project `.venv` as the kernel and run all cells.

---

### 8. Open the Power BI dashboard

Open:

```text
dashboard/varshitha_smart_travel_weather_dashboard.pbix
```

Select:

```text
Home → Refresh
```

Save the refreshed dashboard.

---

## Pipeline Automation

Windows Task Scheduler is used to automate the ETL pipeline.

The scheduled task runs:

```text
run_pipeline.bat
```

The batch file executes:

```text
scripts/run_pipeline.py
```

The automated process:

1. Connects to the OpenWeather API
2. Collects current weather observations
3. Cleans and transforms the data
4. Calculates recommendation indicators
5. Loads the data into PostgreSQL
6. Creates a pipeline log

Logs are stored inside:

```text
logs/
```

---

## Security

Sensitive information is stored only in the local `.env` file.

The following information must not be uploaded to GitHub:

* OpenWeather API key
* PostgreSQL password
* `.env` file
* Virtual environment files
* Sensitive log files
* Personal credentials

The `.gitignore` file should include:

```gitignore
# Credentials
.env

# Virtual environment
.venv/

# Python cache
__pycache__/
*.pyc
*.pyo

# Jupyter temporary files
.ipynb_checkpoints/

# Logs
logs/
*.log

# Raw API JSON files
data/raw/*.json

# Operating-system files
Thumbs.db
.DS_Store
```

Before pushing the project to GitHub, run:

```bash
git status
```

Confirm that `.env` is not listed.

You can also verify it with:

```bash
git check-ignore -v .env
```

---

## Data-Quality Controls

The project includes checks for:

* Missing destination names
* Missing coordinates
* Invalid numeric values
* Invalid date and time values
* Duplicate observations
* Missing temperature values
* Missing humidity values
* Missing wind values
* Missing precipitation values
* Incorrect destination keys
* PostgreSQL foreign-key relationships
* Empty database tables
* API response errors

Missing values are converted into suitable Python or PostgreSQL values before database loading.

---

## Current Limitations

* The project uses current or recently collected weather observations rather than long-term forecasts.
* Weather conditions may change shortly after data collection.
* Destination comparisons depend on the exact API collection time.
* Some precipitation values may be unavailable depending on the API response.
* The comfort score is based on project-defined thresholds.
* The recommendation logic does not consider flight availability, hotel prices, political conditions, visa requirements, or personal health needs.
* Different travellers may have different weather preferences.
* The dashboard is intended for academic analysis and decision support only.
* The dashboard should not replace official weather warnings or travel advisories.

---

## Future Improvements

The project could be extended by:

* Adding five-day or seven-day weather forecasts
* Collecting weather data daily for historical analysis
* Creating monthly and seasonal destination trends
* Adding severe-weather alerts
* Integrating official weather-warning data
* Adding air-quality indicators
* Adding UV index information
* Adding tourism-demand data
* Adding hotel and flight-price information
* Personalising comfort scores by traveller preference
* Adding email or mobile notifications
* Developing predictive travel recommendations
* Publishing the dashboard to Power BI Service
* Deploying the pipeline through Docker
* Using Apache Airflow or cloud orchestration
* Creating a web-based travel recommendation application

---

## Project Outcome

The project delivers an automated Business Intelligence solution for comparing travel weather across European destinations.

It demonstrates the complete data workflow:

```text
OpenWeather API
→ Python Extraction
→ Pandas Transformation
→ Comfort Score Calculation
→ PostgreSQL Storage
→ Jupyter Analysis
→ Power BI Dashboard
→ Travel Recommendation Support
```

The final dashboard allows users to:

* Compare destination weather
* Identify comfortable destinations
* Review outdoor-friendly locations
* Monitor weather risks
* Explore recommendation categories
* Support more informed travel decisions

---

## Disclaimer

This project was created for academic and analytical purposes.

The Travel Weather Comfort Score, weather-risk categories, and travel recommendations are project-specific indicators.

They are not official meteorological warnings, travel-safety guarantees, emergency alerts, or government recommendations.

Travellers should always review official weather forecasts, severe-weather alerts, and government travel guidance before making travel decisions.