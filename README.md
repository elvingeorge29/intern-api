# Book API

A simple REST API built with FastAPI to manage a collection of books. It supports all four CRUD operations, automatic data validation, and error handling.

## Setup

1. Create a virtual environment: `python -m venv venv`
2. Activate it:
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`
3. Install dependencies: `pip install -r requirements.txt`

## Run

Start the server with:
```bash
uvicorn main:app --reload

Once running, you can access the API at http://127.0.0.1:8000 and the interactive docs at http://127.0.0.1:8000/docs.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/books` | List all books (optional `?author=` filter) |
| GET | `/books/{book_id}` | Get one book by its id |
| POST | `/books` | Create a new book |
| PUT | `/books/{book_id}` | Update an existing book |
| DELETE | `/books/{book_id}` | Delete a book |

## Testing
Make sure your virtual environment is active, then run:
```bash
python -m pytest -v

## Project Structure
- `main.py`: The entry point. Connects the routers and initializes the app.
- `schemas.py`: Pydantic models for data validation.
- `routers/books.py`: All the endpoints for the `/books` resource.
- `models.py`: SQLAlchemy database models.

## Data pipelines

The project has two ETL pipelines:

- `etl/weather.py`: Fetches weather data from Open-Meteo for three locations and saves it to `daily_weather`.
- `etl/fred.py`: Fetches commodity prices from FRED for five series and saves it to `commodity_prices`.

### How to run

```bash
python -m etl.weather
python -m etl.fred
```

## Database Tables

The application uses three tables:

- `books`: Stores book records (for the Book API).
- `daily_weather`: Stores daily weather data for multiple locations.
- `commodity_prices`: Stores daily commodity prices from FRED.

### Primary Keys

- `daily_weather`: Composite key (`location_name`, `date`)
- `commodity_prices`: Composite key (`series_id`, `date`)

The composite keys make duplicate rows impossible. Running the clients multiple times will not create duplicates.

### Upsert Behavior

Both `storage.save_weather()` and `storage.save_prices()` use SQLAlchemy's `ON CONFLICT DO UPDATE` to ensure idempotency. If a row already exists, it is updated with the new values instead of being duplicated.

## Data pipelines

The project has two ETL pipelines:

- `etl/weather.py`: Fetches weather data from Open-Meteo for three locations and saves it to `daily_weather`.
- `etl/fred.py`: Fetches commodity prices from FRED for five series and saves it to `commodity_prices`.

### How to run

```bash
python -m etl.weather
python -m etl.fred

## Running every day

### Setting up the scheduled jobs

The pipelines run automatically every morning via macOS launchd:

```bash
./scripts/register_jobs.sh