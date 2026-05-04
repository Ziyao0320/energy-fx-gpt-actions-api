# Energy + FX GPT Actions Starter

This folder contains a visible API key template file: `api_keys_template.env.txt`.

## 1. Create your `.env` file

Copy `api_keys_template.env.txt` and rename the copy to:

```text
.env
```

Then fill in your API keys.

On macOS, files that start with a dot are hidden by default. In Finder, press:

```text
Command + Shift + .
```

to show hidden files.

## 2. Install

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 3. Run

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## 4. Test

```bash
curl "http://127.0.0.1:8000/health"
```

FX realtime:

```bash
curl "http://127.0.0.1:8000/alpha/fx_realtime?from_currency=AUD&to_currency=USD"
```

Combined energy + FX pack:

```bash
curl "http://127.0.0.1:8000/market_pack/energy_fx?news_query=latest%20energy%20storage%20electricity%20market%20Australia&ticker=TSLA&fx_from=AUD&fx_to=USD&city=Sydney&country_code=AU&fred_series_id=DGS10"
```

## 5. Connect to ChatGPT

After deploying to a public HTTPS server, update `servers.url` in `openapi_action_schema.yaml`.

Then paste the schema into:

```text
My GPTs → Configure → Actions → Create new action
```
