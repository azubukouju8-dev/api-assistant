import requests
from langchain_core.tools import tool

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
RATES_URL = "https://open.er-api.com/v6/latest/"
TIMEOUT = 10  # seconds to wait before giving up


# ---------- Plain Python functions (the real work) ----------

def get_weather(city: str) -> dict:
    """Look up the current weather for a city."""
    try:
        # Call 1: city name -> coordinates
        geo = requests.get(
            GEOCODE_URL, params={"name": city, "count": 1}, timeout=TIMEOUT
        )
        geo.raise_for_status()
        results = geo.json().get("results")
        if not results:
            return {"error": f"I couldn't find a city called '{city}'."}
        place = results[0]

        # Call 2: coordinates -> current weather
        weather = requests.get(
            WEATHER_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,wind_speed_10m",
            },
            timeout=TIMEOUT,
        )
        weather.raise_for_status()
        current = weather.json()["current"]

        return {
            "city": place["name"],
            "country": place.get("country", "Unknown"),
            "temperature_c": current["temperature_2m"],
            "wind_speed_kmh": current["wind_speed_10m"],
        }
    except requests.exceptions.Timeout:
        return {"error": "The weather service took too long to respond."}
    except requests.exceptions.RequestException:
        return {"error": "The weather service is unavailable right now."}


def get_exchange_rate(from_currency: str, to_currency: str, amount: float = 1.0) -> dict:
    """Convert an amount from one currency to another."""
    from_code = from_currency.strip().upper()
    to_code = to_currency.strip().upper()
    try:
        response = requests.get(RATES_URL + from_code, timeout=TIMEOUT)
        data = response.json()

        if data.get("result") != "success":
            return {"error": f"'{from_code}' is not a supported currency code."}

        rate = data["rates"].get(to_code)
        if rate is None:
            return {"error": f"'{to_code}' is not a supported currency code."}

        converted = round(amount * rate, 2)
        return {
            "from": from_code,
            "to": to_code,
            "rate": rate,
            "amount": amount,
            "converted": converted,
            "last_updated": data["time_last_update_utc"],
            # Preformatted so the model repeats it instead of rewording the numbers
            "summary": (
                f"{amount:,} {from_code} = {converted:,.2f} {to_code} "
                f"(1 {from_code} = {rate:,.2f} {to_code}; rates last updated "
                f"{data['time_last_update_utc']})"
            ),
        }
    except requests.exceptions.Timeout:
        return {"error": "The currency service took too long to respond."}
    except (requests.exceptions.RequestException, ValueError):
        return {"error": "The currency service is unavailable right now."}


# ---------- LangChain tool definitions (what the LLM sees) ----------

@tool
def weather_tool(city: str) -> dict:
    """Get the current weather (temperature in Celsius and wind speed in km/h)
    for a city. Use this for any question about weather, temperature or wind.
    Input is just the city name, for example 'Kano' or 'London'."""
    return get_weather(city)


@tool
def currency_tool(from_currency: str, to_currency: str, amount: float = 1.0) -> dict:
    """Convert money between two currencies using the latest exchange rate.
    Use this for any question about exchange rates or converting amounts.
    Inputs are 3-letter currency codes, for example from_currency='USD',
    to_currency='NGN', and the amount to convert (default 1)."""
    return get_exchange_rate(from_currency, to_currency, amount)


TOOLS = [weather_tool, currency_tool]


if __name__ == "__main__":
    for t in TOOLS:
        print(t.name, "->", t.description[:60], "...")
        print("   inputs:", list(t.args.keys()))
    print(weather_tool.invoke({"city": "Kano"}))
    print(currency_tool.invoke({"from_currency": "USD", "to_currency": "NGN", "amount": 50}))