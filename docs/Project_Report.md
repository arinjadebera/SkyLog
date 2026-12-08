# SkyLog

## Project Report

### Electronic Flight Logbook for Private Pilots

---

# 1. Abstract

SkyLog is a web-based electronic flight logbook for recording aircraft and
pilot flight activity. It combines a Streamlit user interface with a FastAPI
REST API and a SQLite data store.

Users can create an account, maintain an aircraft fleet, log flights, review
personal flight totals, and export flight records in CSV format. API
authentication and owner-scoped database queries keep each account's
logbook records separate from other users.

The project demonstrates the integration of a Python web interface, a
validated API, relational data models, token-based authentication, and
reporting features in a compact application.

# 2. Introduction

Pilots need a consistent way to maintain records of aircraft, flight dates,
routes, durations, landings, day/night operation, and notes. A digital logbook
can make these records easier to organize and summarize than separate
spreadsheets or paper entries.

SkyLog provides a small full-stack implementation of this workflow. The
Streamlit frontend handles user interaction, while the FastAPI backend
validates requests, enforces authenticated ownership, and persists records
through SQLAlchemy.

This project is intended as a software engineering and learning application.
It is not represented as an approved or certified aviation recordkeeping
system.

# 3. Problem Statement

A useful personal flight logbook should allow a pilot to:

- Keep aircraft details alongside flight records
- Record flights using a repeatable structure
- Review accumulated hours, flights, and landings
- Retrieve a personal history without mixing it with other users' data
- Export records for external review or continued processing

The project addresses these requirements with an authenticated API and a
browser-based interface.

# 4. Objectives

## 4.1 Product objectives

- Provide pilot registration and sign-in
- Support aircraft record creation, display, update, and deletion
- Support flight record creation, display, update, and deletion through the API
- Show dashboard totals and recent flights
- Calculate report statistics and provide CSV download

## 4.2 Software engineering objectives

- Separate UI, API, validation, authentication, and persistence concerns
- Define a relational data model for users, aircraft, and flights
- Validate user-provided API data with Pydantic schemas
- Scope protected database operations to the authenticated account
- Document setup, operation, routes, limitations, and design decisions

# 5. System Overview

## 5.1 Architecture

```text
Pilot
  │
  ▼
Streamlit Web Interface
  │  HTTP requests (Requests)
  ▼
FastAPI REST API
  ├── Authentication and JWT validation
  ├── Pydantic request validation
  ├── User-scoped endpoint logic
  ▼
SQLAlchemy ORM
  │
  ▼
SQLite database (skylog.db)
```

The Streamlit app is a separate process from the FastAPI backend. Its API
client is configured with `SKYLOG_API_URL`, which defaults to the local API
address.

## 5.2 Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| User interface | Streamlit | Login, navigation, forms, tables, metrics, and downloads |
| UI styling | CSS | Shared dark theme and page/component appearance |
| HTTP client | Requests | Calls the backend API with a request timeout |
| API | FastAPI | Authentication and application endpoints |
| Request/response validation | Pydantic | Validates API input and serializes selected responses |
| ORM | SQLAlchemy | Database engine, sessions, queries, and model mapping |
| Database | SQLite | Local persistent storage |
| Token authentication | python-jose | Creates and verifies signed access tokens |
| Password hashing | Passlib/bcrypt | Stores password hashes rather than plaintext passwords |

## 5.3 Project structure

```text
SkyLog/
├── app/
│   ├── auth/
│   │   ├── dependencies.py
│   │   ├── hashing.py
│   │   └── jwt_handler.py
│   ├── database/
│   │   ├── database.py
│   │   └── models.py
│   ├── routers/
│   │   ├── aircraft.py
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── flights.py
│   │   ├── reports.py
│   │   └── search.py
│   ├── schemas/
│   │   ├── aircraft.py
│   │   ├── auth.py
│   │   └── flight.py
│   └── main.py
├── docs/
│   ├── images/
│   ├── Engineering_Decisions.md
│   └── Project_Report.md
├── frontend/
│   ├── assets/style.css
│   ├── services/api.py
│   └── app.py
├── requirements.txt
├── README.md
└── skylog.db
```

`app/routers/search.py` contains a filter-based search implementation but
is not included in the router registration in `app/main.py`; search is
therefore not part of the currently exposed API.

# 6. Data Model and Persistence

## 6.1 Entities

### User

The user record stores a name, unique email address, password hash, and
created/updated timestamps. Passwords are hashed before persistence.

### Aircraft

An aircraft belongs to one user and stores its registration, manufacturer,
model, aircraft type, and engine type. Registrations are normalized to
uppercase and checked for duplicates within that user's fleet.

### Flight

A flight belongs to one user and references an aircraft. It stores:

- Flight date
- Departure and arrival airport identifiers/text
- Flight duration in hours
- Landing count
- Day/night operation category
- Optional remarks
- Creation timestamp

## 6.2 Entity relationships

```text
User (1) ───────── (many) Aircraft
User (1) ───────── (many) Flight
Aircraft (1) ───── (many) Flight
```

The API checks that a selected aircraft belongs to the authenticated user
before creating or updating a flight. Aircraft with existing flight records
cannot be deleted, preserving those references.

## 6.3 Database behavior

SQLAlchemy creates the SQLite engine and session factory. The database file
path is resolved relative to the project root, so starting the API from a
different working directory does not create a second database. Tables are
created at API startup using the SQLAlchemy metadata.

The current project does not include schema migration tooling. Existing
database schema changes therefore require a deliberate migration strategy
before upgrading deployed data.

# 7. Application Workflows

## 7.1 Registration and login

1. A pilot submits a name, email, and password in the Streamlit interface.
2. The frontend submits the data to `POST /api/auth/register`.
3. The API validates the email and required fields, normalizes the email,
   hashes the password, and saves the user.
4. The pilot signs in through `POST /api/auth/login`.
5. On successful credential verification, the API issues a signed access
   token. The frontend sends the token in the `Authorization` header for
   protected requests.

## 7.2 Aircraft management

The Aircraft page lets a pilot add aircraft, view the fleet, edit aircraft
details, and delete an aircraft that has no logged flights. The API enforces
account ownership and rejects duplicate registrations for the same user.

## 7.3 Flight logging

The Flights page requires at least one aircraft. A pilot selects an aircraft,
enters date, airports, duration, landings, operation category, and optional
remarks, then saves the record. The API verifies aircraft ownership and
normalizes airport strings to uppercase.

The current UI provides flight creation, listing, and deletion. Flight updates
are available through the API but are not yet exposed as an interface action.

## 7.4 Dashboard and reports

The Dashboard summarizes the account's total flights, flight hours, landings,
and aircraft, and lists up to five recent flights. Reports display overall
flight statistics and provide a CSV export of the account's flight records.

## 7.5 Request flow

```text
User action
    │
    ▼
Streamlit page
    │
    ▼
frontend/services/api.py
    │  JSON + optional bearer token
    ▼
FastAPI router
    │
    ├── Validate payload
    ├── Authenticate token when required
    ├── Filter records by account owner
    ▼
SQLAlchemy session
    │
    ▼
SQLite
```

# 8. API Reference

The interactive API reference is available at `/docs` while the API is
running. All routes under the protected sections below require a bearer
access token.

## 8.1 Authentication

| Method | Path | Purpose | Auth |
|---|---|---|---|
| `POST` | `/api/auth/register` | Create a pilot account; returns HTTP 201 | No |
| `POST` | `/api/auth/login` | Verify credentials and return an access token | No |
| `GET` | `/api/auth/me` | Return the authenticated user | Yes |

## 8.2 Aircraft

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/aircraft/` | Add an aircraft; returns HTTP 201 |
| `GET` | `/api/aircraft/` | List the current user's aircraft |
| `GET` | `/api/aircraft/{aircraft_id}` | Retrieve an owned aircraft |
| `PUT` | `/api/aircraft/{aircraft_id}` | Replace an owned aircraft's details |
| `DELETE` | `/api/aircraft/{aircraft_id}` | Delete an aircraft if no flights reference it |

## 8.3 Flights

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/flights/` | Add a flight; returns HTTP 201 |
| `GET` | `/api/flights/` | List flights, paginated with `page` and `size` |
| `GET` | `/api/flights/{flight_id}` | Retrieve an owned flight |
| `PUT` | `/api/flights/{flight_id}` | Replace an owned flight's details |
| `DELETE` | `/api/flights/{flight_id}` | Delete an owned flight |

The flight-list endpoint defaults to page `1` and size `10`; size is limited
to `1` through `100`.

## 8.4 Dashboard and reports

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/dashboard/` | Return account totals and up to five recent flights |
| `GET` | `/api/reports/statistics` | Return total flights, hours, landings, average, and longest flight |
| `GET` | `/api/reports/export/csv` | Download the account's flight log as CSV |

# 9. Validation and Error Handling

Pydantic schemas validate registration, aircraft, and flight request fields.
Examples of current checks include:

- Valid email format on registration and login
- Minimum registration name and password lengths
- Allowed aircraft and engine categories
- Flight duration greater than zero and at most 24 hours
- Landing count from zero to 100
- Airport text length between three and ten characters
- Flight operation category: `Day`, `Night`, or `Day/Night`

Protected API operations filter by owner ID. Missing records return `404`;
duplicate aircraft registrations and attempts to delete aircraft used by
flights return `409`. Invalid or expired access tokens are rejected with
`401`.

The frontend API client applies a timeout and presents a clear unavailable
message when the API cannot be reached.

# 10. Application Screenshots

### Login

![SkyLog login screen](images/login.png)

### Dashboard

![SkyLog dashboard](images/dashboard.png)

### Aircraft

![SkyLog aircraft management page](images/aircraft.png)

### Flights

![SkyLog flight log page](images/flights.png)

### Reports

![SkyLog reports page](images/reports.png)

# 11. Installation and Execution

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Configure a private token-signing secret before starting the API:

```powershell
$env:SKYLOG_SECRET_KEY = "replace-with-a-long-random-secret"
```

Start the backend from the project root:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal:

```powershell
Set-Location frontend
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

The app is served at `http://127.0.0.1:8501`; the API documentation is served
at `http://127.0.0.1:8000/docs`.

# 12. Verification Status

The source files have been syntax-checked, and the API and interface have been
manually exercised during development, including account login, aircraft and
flight creation, dashboard totals, and report statistics. The repository
currently contains no automated test suite; automated regression coverage is
a recommended next step.

# 13. Limitations and Future Improvements

## Current limitations

- No automated unit or integration tests
- No database migration framework
- The default JWT signing key is intended only for local development
- The Streamlit UI does not currently edit flight records
- The flight search router is not registered by the FastAPI application
- SQLite is not intended for high-concurrency production workloads
- No backup, account recovery, or role-management workflow is implemented
- The project is not certified for regulatory logbook use or flight operations

## Future improvements

- Add unit and API integration tests
- Add database migrations and a documented backup/restore process
- Expose flight editing in the user interface
- Register and test the flight-search endpoint, or remove the unused router
- Add pagination controls to the flight history interface
- Add configuration validation for production secrets and API origins
- Evaluate PostgreSQL for multi-user deployment
- Add deployment packaging and operational monitoring

# 14. Conclusion

SkyLog demonstrates an end-to-end Python web application for personal flight
recordkeeping. Its separation of the Streamlit client, FastAPI service, and
SQLAlchemy persistence layer creates a clear basis for learning and further
development. Its current feature set supports account-scoped aircraft and
flight management, summary reporting, and export, while the documented
limitations identify the work required before any broader deployment.
