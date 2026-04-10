# Market Weather Correlation Analysis

## Overview
This project explores whether temperature near major stock exchanges correlates with trading volume.

## Features
- User selects exchange
- Inputs stock ticker and date range
- Pulls real weather data (Open-Meteo)
- Pulls real market data (Yahoo Finance)
- Merges datasets
- Calculates correlation
- Visualises results with a scatter plot

## How to Run
```bash
pip install -r requirements.txt
python market_weather_analysis.py
