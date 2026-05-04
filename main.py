from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict, Any, List
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Energy FX Market Research API",
    version="1.0.0",
    description="Middleware API for connecting ChatGPT Actions to Tavily, Firecrawl, Alpha Vantage, OpenWeather, and FRED."
)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
FRED_API_KEY = os.getenv("FRED_API_KEY", "")


def require_key(key_value: str, key_name: str):
    if not key_value:
        raise HTTPException(status_code=500, detail=f"Missing environment variable: {key_name}")


def get_json(url: str, params: Optional[dict] = None, headers: Optional[dict] = None) -> Dict[str, Any]:
    try:
        r = requests.get(url, params=params, headers=headers or {}, timeout=25)
        r.raise_for_status()
        return r.json()
    except requests.HTTPError:
        raise HTTPException(status_code=r.status_code, detail=r.text[:800])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def post_json(url: str, payload: dict, headers: Optional[dict] = None) -> Dict[str, Any]:
    try:
        r = requests.post(url, json=payload, headers=headers or {}, timeout=45)
        r.raise_for_status()
        return r.json()
    except requests.HTTPError:
        raise HTTPException(status_code=r.status_code, detail=r.text[:800])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok", "message": "Energy FX Market Research API is running."}


@app.get("/tavily/search")
def tavily_search(
    query: str = Query(..., description="Search query, e.g. latest energy storage policy Australia."),
    max_results: int = Query(8, ge=1, le=20),
    topic: str = Query("news", description="general or news."),
    days: int = Query(7, ge=1, le=30),
    include_answer: bool = Query(True),
    search_depth: str = Query("advanced", description="basic or advanced.")
):
    require_key(TAVILY_API_KEY, "TAVILY_API_KEY")
    payload = {
        "query": query,
        "max_results": max_results,
        "topic": topic,
        "include_answer": include_answer,
        "search_depth": search_depth,
        "days": days
    }
    headers = {"Authorization": f"Bearer {TAVILY_API_KEY}", "Content-Type": "application/json"}
    return post_json("https://api.tavily.com/search", payload, headers=headers)


@app.post("/tavily/extract")
def tavily_extract(urls: List[HttpUrl]):
    require_key(TAVILY_API_KEY, "TAVILY_API_KEY")
    payload = {"urls": [str(u) for u in urls]}
    headers = {"Authorization": f"Bearer {TAVILY_API_KEY}", "Content-Type": "application/json"}
    return post_json("https://api.tavily.com/extract", payload, headers=headers)


class FirecrawlScrapeRequest(BaseModel):
    url: HttpUrl
    formats: Optional[List[str]] = ["markdown"]


@app.post("/firecrawl/scrape")
def firecrawl_scrape(data: FirecrawlScrapeRequest):
    require_key(FIRECRAWL_API_KEY, "FIRECRAWL_API_KEY")
    payload = {"url": str(data.url), "formats": data.formats or ["markdown"]}
    headers = {"Authorization": f"Bearer {FIRECRAWL_API_KEY}", "Content-Type": "application/json"}
    return post_json("https://api.firecrawl.dev/v2/scrape", payload, headers=headers)


@app.get("/alpha/stock_quote")
def alpha_stock_quote(symbol: str = Query(..., description="Stock ticker, e.g. TSLA, NEE, ENPH, FSLR.")):
    require_key(ALPHA_VANTAGE_API_KEY, "ALPHA_VANTAGE_API_KEY")
    params = {"function": "GLOBAL_QUOTE", "symbol": symbol.upper(), "apikey": ALPHA_VANTAGE_API_KEY}
    return get_json("https://www.alphavantage.co/query", params=params)


@app.get("/alpha/daily_series")
def alpha_daily_series(
    symbol: str = Query(..., description="Stock ticker, e.g. TSLA, NEE, ENPH, FSLR."),
    outputsize: str = Query("compact", description="compact or full.")
):
    require_key(ALPHA_VANTAGE_API_KEY, "ALPHA_VANTAGE_API_KEY")
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol.upper(),
        "outputsize": outputsize,
        "apikey": ALPHA_VANTAGE_API_KEY
    }
    return get_json("https://www.alphavantage.co/query", params=params)


@app.get("/alpha/fx_realtime")
def alpha_fx_realtime(
    from_currency: str = Query(..., description="Base currency, e.g. AUD, USD, EUR, CNY."),
    to_currency: str = Query(..., description="Quote currency, e.g. USD, CNY, JPY.")
):
    require_key(ALPHA_VANTAGE_API_KEY, "ALPHA_VANTAGE_API_KEY")
    params = {
        "function": "CURRENCY_EXCHANGE_RATE",
        "from_currency": from_currency.upper(),
        "to_currency": to_currency.upper(),
        "apikey": ALPHA_VANTAGE_API_KEY
    }
    return get_json("https://www.alphavantage.co/query", params=params)


@app.get("/alpha/fx_daily")
def alpha_fx_daily(
    from_symbol: str = Query(..., description="Base currency, e.g. AUD, USD, EUR, CNY."),
    to_symbol: str = Query(..., description="Quote currency, e.g. USD, CNY, JPY."),
    outputsize: str = Query("compact", description="compact or full.")
):
    require_key(ALPHA_VANTAGE_API_KEY, "ALPHA_VANTAGE_API_KEY")
    params = {
        "function": "FX_DAILY",
        "from_symbol": from_symbol.upper(),
        "to_symbol": to_symbol.upper(),
        "outputsize": outputsize,
        "apikey": ALPHA_VANTAGE_API_KEY
    }
    return get_json("https://www.alphavantage.co/query", params=params)


@app.get("/openweather/current")
def openweather_current(
    city: str = Query(..., description="City name, e.g. Sydney, Melbourne, Perth, Shanghai."),
    country_code: Optional[str] = Query(None, description="Optional country code, e.g. AU, CN, US."),
    units: str = Query("metric", description="metric, imperial, or standard.")
):
    require_key(OPENWEATHER_API_KEY, "OPENWEATHER_API_KEY")
    q = f"{city},{country_code}" if country_code else city
    params = {"q": q, "appid": OPENWEATHER_API_KEY, "units": units}
    return get_json("https://api.openweathermap.org/data/2.5/weather", params=params)


@app.get("/openweather/forecast5")
def openweather_forecast5(
    city: str = Query(..., description="City name, e.g. Sydney, Melbourne, Perth, Shanghai."),
    country_code: Optional[str] = Query(None, description="Optional country code, e.g. AU, CN, US."),
    units: str = Query("metric", description="metric, imperial, or standard.")
):
    require_key(OPENWEATHER_API_KEY, "OPENWEATHER_API_KEY")
    q = f"{city},{country_code}" if country_code else city
    params = {"q": q, "appid": OPENWEATHER_API_KEY, "units": units}
    return get_json("https://api.openweathermap.org/data/2.5/forecast", params=params)


@app.get("/fred/search")
def fred_search(search_text: str = Query(...), limit: int = Query(10, ge=1, le=50)):
    require_key(FRED_API_KEY, "FRED_API_KEY")
    params = {"api_key": FRED_API_KEY, "file_type": "json", "search_text": search_text, "limit": limit}
    return get_json("https://api.stlouisfed.org/fred/series/search", params=params)


@app.get("/fred/observations")
def fred_observations(
    series_id: str = Query(..., description="FRED series ID, e.g. FEDFUNDS, DGS10, CPIAUCSL, UNRATE."),
    observation_start: Optional[str] = Query(None, description="YYYY-MM-DD."),
    observation_end: Optional[str] = Query(None, description="YYYY-MM-DD."),
    units: Optional[str] = Query(None),
    frequency: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000)
):
    require_key(FRED_API_KEY, "FRED_API_KEY")
    params = {
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "series_id": series_id,
        "limit": limit,
        "sort_order": "desc"
    }
    if observation_start:
        params["observation_start"] = observation_start
    if observation_end:
        params["observation_end"] = observation_end
    if units:
        params["units"] = units
    if frequency:
        params["frequency"] = frequency
    return get_json("https://api.stlouisfed.org/fred/series/observations", params=params)


@app.get("/market_pack/energy_fx")
def market_pack_energy_fx(
    news_query: str = Query("latest energy storage electricity market news"),
    ticker: str = Query("TSLA"),
    fx_from: str = Query("AUD"),
    fx_to: str = Query("USD"),
    city: str = Query("Sydney"),
    country_code: str = Query("AU"),
    fred_series_id: str = Query("DGS10")
):
    result = {"inputs": {
        "news_query": news_query,
        "ticker": ticker,
        "fx_pair": f"{fx_from}/{fx_to}",
        "city": city,
        "country_code": country_code,
        "fred_series_id": fred_series_id
    }}

    checks = [
        ("news", lambda: tavily_search(news_query, 5, "news", 7, True, "advanced")),
        ("stock_quote", lambda: alpha_stock_quote(ticker)),
        ("fx_realtime", lambda: alpha_fx_realtime(fx_from, fx_to)),
        ("weather_current", lambda: openweather_current(city, country_code, "metric")),
        ("macro_observations", lambda: fred_observations(fred_series_id, None, None, None, None, 20)),
    ]

    for name, fn in checks:
        try:
            result[name] = fn()
        except Exception as e:
            result[name] = {"error": str(e)}

    return result
