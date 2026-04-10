import requests
import pandas as pd
import yfinance as yf
import numpy as np
import matplotlib.pyplot as plt


def run_analysis(start_date, end_date, ticker, exchange_name, lat, lon):
    print("1. Function started")

    # --- WEATHER ---
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean",
        "timezone": "UTC"
    }

    print("2. Getting weather data")
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        weather_data = response.json()
    except Exception as e:
        print(f"Error getting weather data: {e}")
        return None, None

    print("3. Weather data received")

    if "daily" not in weather_data:
        print("Error: Weather API did not return daily data.")
        return None, None

    times = weather_data["daily"].get("time")
    temps = weather_data["daily"].get("temperature_2m_mean")

    if not times or not temps:
        print(f"Error: No weather data returned for {exchange_name} between {start_date} and {end_date}.")
        return None, None

    weather_df = pd.DataFrame({
        "date": times,
        "temperature": temps
    })
    weather_df["date"] = pd.to_datetime(weather_df["date"])

    print("4. Weather dataframe built")

    # --- STOCK ---
    print("5. Getting stock data")
    try:
        stock_data = yf.download(ticker, start=start_date, end=end_date, progress=False)
    except Exception as e:
        print(f"Error getting stock data for {ticker}: {e}")
        return None, None

    print("6. Stock data received")

    if stock_data.empty:
        print(f"Error: No stock data returned for ticker '{ticker}' between {start_date} and {end_date}.")
        print("Check the ticker is valid and the date range includes trading days.")
        return None, None

    stock_df = stock_data.reset_index()[["Date", "Volume"]]
    stock_df.columns = ["date", "volume"]
    stock_df["date"] = pd.to_datetime(stock_df["date"])

    print("7. Stock dataframe built")

    # --- MERGE ---
    merged = pd.merge(weather_df, stock_df, on="date", how="inner")

    print("8. Merge done")

    if merged.empty:
        print("Error: No overlapping data between weather and stock.")
        return None, None

    if len(merged) < 2:
        print("Error: Not enough overlapping data points to calculate a correlation.")
        return None, None

    # --- CORRELATION ---
    correlation = np.corrcoef(merged["temperature"], merged["volume"])[0, 1]

    # --- PLOT ---
    print("9. About to plot graph")

    plt.figure(figsize=(8, 6))
    plt.scatter(merged["temperature"], merged["volume"], color="grey")

    z = np.polyfit(merged["temperature"], merged["volume"], 1)
    p = np.poly1d(z)
    plt.plot(merged["temperature"], p(merged["temperature"]), color="red", linewidth=2)

    plt.xlabel("Temperature (°C)")
    plt.ylabel("Trading Volume")
    plt.title(f"{exchange_name}: Temperature vs Trading Volume")

    plt.ticklabel_format(style='plain', axis='y')  # removes 1e8

    plt.grid(True)
    plt.show()

    print(f"{exchange_name} correlation: {correlation:.3f}")
    print(f"Data points used: {len(merged)}")
    print("10. Graph window closed")

    return correlation, merged

exchange_options = {
    "1": ("New York (NYSE)", 40.707, -74.011),
    "2": ("NASDAQ", 40.757, -73.985),
    "3": ("London (LSE)", 51.515, -0.099),
    "4": ("Tokyo (TSE)", 35.682, 139.774),
    "5": ("Hong Kong (HKEX)", 22.283, 114.159),
    "6": ("Frankfurt", 50.110, 8.631),
    "7": ("Paris (Euronext)", 48.891, 2.238)
}

print("\nChoose a stock exchange:")
for key, (name, _, _) in exchange_options.items():
    print(f"{key}. {name}")

choice = input("Enter the number: ").strip()

if choice not in exchange_options:
    print("Invalid choice. Please run again.")
    exit()

exchange_name, lat, lon = exchange_options[choice]

start_date = input("Enter start date (YYYY-MM-DD): ").strip()
end_date = input("Enter end date (YYYY-MM-DD): ").strip()
ticker = input("Enter stock ticker (e.g. SPY, ISF.L): ").strip()

run_analysis(start_date, end_date, ticker, exchange_name, lat, lon)
