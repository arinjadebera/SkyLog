# SkyLog

> An electronic flight logbook for private pilots, with aircraft management,
> flight records, personal statistics, and CSV export.

SkyLog is a Python web application built with a Streamlit interface and a
FastAPI REST API. Pilot accounts own their aircraft and flight records. The API
uses JWT bearer tokens to protect user-specific operations, and SQLAlchemy
stores data in a local SQLite database.

## Features

- Register and sign in to a pilot account
- Manage an aircraft fleet and prevent duplicate registrations per account
- Log flights and review flight history
- View total flights, hours, landings, and aircraft on a dashboard
- View report statistics and export flight records to CSV
- Access the REST API and interactive OpenAPI documentation
- Keep account-owned aircraft and flights isolated in API queries

## Application screenshots

| Login | Dashboard |
|---|---|
| ![SkyLog login screen](docs/images/login.png) | ![SkyLog dashboard](docs/images/dashboard.png) |

| Aircraft | Flights |
|---|---|
| ![SkyLog aircraft page](docs/images/aircraft.png) | ![SkyLog flights page](docs/images/flights.png) |

| Reports |
|---|
| ![SkyLog reports page](docs/images/reports.png) |

## Technology

- Python 3.10+
- FastAPI and Uvicorn
- Streamlit
- SQLAlchemy and SQLite
- Pydantic
- Requests and Pandas
- JWT authentication and password hashing

## Project structure

```text
SkyLog/
├── app/
│   ├── auth/                 # Password hashing, JWTs, request authentication
│   ├── database/             # SQLAlchemy engine and data models
│   ├── routers/              # Authentication, aircraft, flights, dashboard, reports
│   ├── schemas/              # Request validation and response models
│   └── main.py               # FastAPI app and router registration
├── docs/
│   ├── images/               # Application screenshots
│   ├── Engineering_Decisions.md
│   └── Project_Report.md
├── frontend/
│   ├── assets/style.css      # Streamlit theme and component styles
│   ├── services/api.py       # HTTP client for the FastAPI backend
│   └── app.py                # Streamlit user interface
├── requirements.txt
├── README.md
└── skylog.db                 # Created/used at the project root
```

`app/routers/search.py` contains a flight-search router, but it is not currently
registered by `app/main.py`; therefore `/api/search/flights` is not available
from the running API.

## Setup

Run these commands from the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, either adjust the
execution policy for your user or run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Configuration

Set the optional environment variables before starting the API:

```powershell
$env:SKYLOG_SECRET_KEY = "replace-with-a-long-random-secret"
$env:SKYLOG_API_URL = "http://127.0.0.1:8000"
```

`SKYLOG_SECRET_KEY` is used to sign access tokens. The built-in fallback is for
local development only; set a unique, unpredictable value for any shared or
deployed environment. `SKYLOG_API_URL` configures the frontend's API address
and defaults to `http://127.0.0.1:8000`.

The SQLite database is stored as `skylog.db` in the project root, independent of
the current working directory. Tables are created when the API starts.

## Run locally

Start the API in a terminal opened at the project root:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, start the Streamlit interface:

```powershell
Set-Location frontend
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open the application and API documentation:

- Web application: <http://127.0.0.1:8501>
- API root: <http://127.0.0.1:8000/>
- Interactive API documentation: <http://127.0.0.1:8000/docs>

## API overview

Protected endpoints require an `Authorization: Bearer <access_token>` header.
Register and log in using the authentication endpoints to obtain a token.

| Area | Method and path | Access |
|---|---|---|
| Health/root | `GET /` | Public |
| Register | `POST /api/auth/register` | Public |
| Login | `POST /api/auth/login` | Public |
| Current account | `GET /api/auth/me` | Authenticated |
| Aircraft collection | `GET`, `POST /api/aircraft/` | Authenticated |
| Aircraft item | `GET`, `PUT`, `DELETE /api/aircraft/{aircraft_id}` | Authenticated |
| Flight collection | `GET`, `POST /api/flights/` | Authenticated |
| Flight item | `GET`, `PUT`, `DELETE /api/flights/{flight_id}` | Authenticated |
| Dashboard | `GET /api/dashboard/` | Authenticated |
| Statistics | `GET /api/reports/statistics` | Authenticated |
| CSV export | `GET /api/reports/export/csv` | Authenticated |

Flight listing accepts `page` (default `1`) and `size` (default `10`, maximum
`100`) query parameters. Aircraft registrations are unique per account.
Aircraft with recorded flights cannot be deleted, preserving the aircraft link
in the logbook.

The API supports flight updates; the current Streamlit interface supports
creating and deleting flights but does not yet expose flight editing.

## Data model

```text
User 1 ───── * Aircraft
User 1 ───── * Flight
Aircraft 1 ─ * Flight
```

Each aircraft and flight has an owner. Flight creation validates that the
selected aircraft belongs to the authenticated user. Request schemas validate
flight duration, landing count, airport text, and operation type.

## Documentation

- [Project report](docs/Project_Report.md)
- [Engineering decisions](docs/Engineering_Decisions.md)

## Current scope and limitations

- SQLite is suitable for local and small demonstration deployments; a
  multi-user production service should use a managed database and migrations.
- The default token-signing secret is not appropriate for deployment.
- The current flight UI has no edit workflow, although the API provides `PUT`.
- The search router is not registered in the API.
- There is no automated test suite in the repository at this time.
- SkyLog is a personal logbook application, not a certified aviation record
  system or a substitute for official operational procedures.

## License

No license file is currently included. All rights remain with the project
author unless a license is added.
