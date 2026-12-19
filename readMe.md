# 1. Introduction
This project implements an automated data ingestion pipeline connected to **Open-Meteo**, continuously feeding a **Supabase** database that serves as the foundation for time-series analysis and reporting.

# 2. Project Goal
Ingest real-time hourly weather observations for Hampstead (London), maintain an incremental time series, and run a focused exploratory analysis.

# 3. Problem Definition and Challenges
* Connecting reliably to an external data provider.
* Handling a recurring flow of incoming records that grows the dataset over time.
* Validating and exploring the resulting time series (including separating real observations from forecasts).
* Out of scope: no predictive modeling is implemented in this version.

# 4. Contextual Background
The main goal of this project is to understand what can happen in "real life" when data are not taken from a spreadsheet to download once from any site, but from a dtabase that is constantly fed by every-day transaction/information.

The data source is Open-Meteo (https://open-meteo.com/en/docs) which is an open-source API (application programming interface) highly reliable designed to provide with weather forecast and weather time series.
Open-Meteo is well suited to these kind of data engineering e MLOps projects since:

1. it's free and does not require mandatory API keys (No-Auth) which simplies both ingestion script coding and .env file configuration.

2. World-wide coverage.

3. It's ideal for time-series ingestion. It's pretty suited to create an hystorical and incremental database on Supabase.


To quey Opn-Meteo, a python script will make an HTTP GET call provide the coordinates the exactly localize the area of interest (Hampstead). We'll also specify daily weather parameters we want to study, such as air temperature (temperature_2m), relative humidity (relative_humidity_2m), precipitation (precipitation) and wind and direction speed (wind_speed_10m, wind_direction_10m).
