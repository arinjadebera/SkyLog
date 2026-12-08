# Engineering Decisions

## SkyLog Electronic Flight Logbook

This document records the main architectural and implementation decisions
behind SkyLog, including the reasoning, alternatives, trade-offs, and areas
for future improvement.

---

# 1. Separate the User Interface from the API

## Decision

SkyLog uses a Streamlit frontend that communicates with a FastAPI backend over
HTTP. The frontend API calls are centralized in `frontend/services/api.py`.

## Reason

The application has separate responsibilities: presenting forms and reports,
validating and authorizing requests, and storing records. Keeping these
responsibilities in separate layers makes the application easier to follow
and allows the UI and API to evolve independently.

## Alternative considered

Implement all functionality, database access, and UI behavior in a single
Streamlit script.

## Why it was not selected

A monolithic script would mix presentation, authentication, persistence, and
business rules. That makes ownership checks and later API reuse harder to
maintain.

## Future improvement

The API could support a separate browser or mobile client without changing
the data model and core endpoint logic.

# 2. FastAPI for the Backend

## Decision

FastAPI is used to expose account, aircraft, flight, dashboard, and reporting
operations as REST endpoints.

## Reason

FastAPI provides request parsing, dependency injection, Pydantic validation,
and automatically generated OpenAPI documentation. These capabilities are
well suited to a small Python API.

## Alternative considered

Handle frontend actions by querying the database directly from Streamlit.

## Why it was not selected

Direct database access from the UI would couple presentation code to
persistence and bypass a single authorization and validation boundary.

# 3. Streamlit for the User Interface

## Decision

The web interface is built with Streamlit and styled with a shared CSS file.

## Reason

The application is Python-focused. Streamlit supports forms, navigation,
metrics, data tables, and file downloads without introducing a separate
frontend build system.

## Alternative considered

Build a separate React or other JavaScript frontend.

## Why it was not selected

A second frontend stack would increase implementation and deployment
complexity for the current project scope.

## Trade-off

Streamlit provides rapid development but less control over client-side
behavior than a dedicated frontend framework. CSS customizations also depend
on Streamlit's rendered component structure and should be checked when
upgrading Streamlit.

# 4. SQLite and SQLAlchemy

## Decision

The application uses SQLite through SQLAlchemy. The database file path is
resolved relative to the project root.

## Reason

SQLite is simple to run locally and requires no separate database service.
SQLAlchemy provides a consistent ORM layer and keeps database operations
separate from API request handling.

## Alternative considered

Use PostgreSQL or MySQL from the beginning.

## Why it was not selected

An external database would add configuration and infrastructure requirements
that are unnecessary for a local learning project.

## Trade-off

SQLite is not intended for high-write concurrency or horizontally scaled
deployment. Schema tables are created at startup, and the repository does
not yet include a migration framework.

## Future improvement

Introduce migrations, backup procedures, and a production database profile
before deploying for multiple concurrent users.

# 5. Explicit User Ownership

## Decision

Aircraft and flight queries are scoped to the current authenticated user.
Flight creation and update also verify that the selected aircraft belongs to
that user.

## Reason

The application supports multiple accounts in one database. Scoping all
protected operations to the authenticated identity prevents one account from
reading or modifying another account's records through the API.

## Alternative considered

Authenticate users but rely on the frontend to show only their own records.

## Why it was not selected

Frontend filtering is not an authorization boundary; a client can send
arbitrary record IDs. Ownership must be enforced by backend queries.

# 6. JWT Authentication and Password Hashing

## Decision

Passwords are hashed with Passlib/bcrypt. Successful login issues a signed
JWT access token, which the frontend sends as a bearer token.

## Reason

Passwords should not be stored in plaintext. A signed token allows the API to
authenticate subsequent requests without sending the password again.

## Alternative considered

Store plaintext passwords or maintain an in-memory login state only in the
frontend.

## Why it was not selected

Plaintext password storage is unsafe, and frontend-only state does not
authenticate API requests.

## Operational requirement

The built-in JWT key is a development fallback. Any shared or deployed
instance must provide a private, unpredictable `SKYLOG_SECRET_KEY`. Secret
rotation invalidates tokens signed with the previous key.

## Future improvement

Add configuration validation that refuses non-development startup with the
fallback key, and define an explicit token refresh/revocation strategy if the
deployment needs one.

# 7. Pydantic Request Validation

## Decision

Pydantic schemas validate authentication, aircraft, and flight request
payloads, including value ranges and allowed categories.

## Reason

Validation at the API boundary gives callers consistent errors and prevents
invalid values from reaching business logic and the database.

## Alternative considered

Accept arbitrary JSON and validate only in Streamlit forms.

## Why it was not selected

The API can have clients other than the current Streamlit app. Server-side
validation is required even if the UI also performs basic checks.

# 8. Preserve Aircraft Referenced by Flights

## Decision

Deleting an aircraft that has any associated flight is rejected with a
conflict response.

## Reason

Historical flight records should continue to refer to the aircraft used for
those flights. Deleting the aircraft would otherwise create a broken
reference or require deleting logbook history.

## Alternative considered

Cascade-delete all flights when an aircraft is deleted.

## Why it was not selected

Deleting historical records as a side effect of a fleet cleanup would be
unexpected and risks loss of logbook data.

# 9. CSV Export

## Decision

The Reports API generates a CSV containing the authenticated user's flight
records, and the Streamlit interface offers it as a download.

## Reason

CSV is a simple interoperable format that can be opened in spreadsheet
software or imported into other systems.

## Trade-off

The export currently includes flight information but does not include a
separate aircraft registration column. Export format changes should be
documented to avoid surprising users who rely on a stable column set.

# 10. Local Database Path and Startup Table Creation

## Decision

The database file is located relative to the project source rather than the
process's current working directory, and SQLAlchemy metadata creates missing
tables during API startup.

## Reason

This prevents running the API from another directory from silently creating
or opening a different `skylog.db`.

## Alternative considered

Use a relative URL such as `sqlite:///./skylog.db` and rely on callers to
start the process from the project root.

## Why it was not selected

The database location would depend on the terminal's current directory and
could lead to multiple unintended database files.

## Future improvement

Use database migrations to make schema changes explicit and repeatable.

# 11. Centralized Frontend API Client

## Decision

HTTP calls, bearer token attachment, timeout handling, and base URL
configuration are centralized in `frontend/services/api.py`.

## Reason

Centralization avoids duplicated request setup across pages and provides one
place to configure the API URL and network timeout.

## Trade-off

The UI reports a generic service-unavailable message for network failures.
More detailed operational diagnostics could be added through structured
logging without exposing sensitive data to end users.

# 12. Local Development Configuration

## Decision

The API allows the local Streamlit origins `localhost:8501` and
`127.0.0.1:8501` through CORS. The frontend API base URL and JWT signing key
can be supplied through environment variables.

## Reason

The frontend and API are run as separate local processes during development.
Configurable origins and API URLs make this setup straightforward.

## Limitation

The configured CORS origins target local development. A deployed environment
must set appropriate origin policy and secure hosting settings.

# 13. Documentation and Scope Transparency

## Decision

Documentation distinguishes between capabilities provided by the API and
actions currently exposed by the UI. It also calls out the unregistered
search router, lack of automated tests, and non-certified status.

## Reason

Documentation should describe the checked-in implementation rather than
implying that planned or partially implemented features are already
available.

## Engineering principle

> Document the behavior users can run today, and label planned behavior as
> future work.

# Overall Engineering Philosophy

SkyLog prioritizes a clear separation of concerns, account-scoped data
access, simple local setup, and honest documentation of trade-offs. The
current application is a useful foundation for a personal logbook prototype;
production use would require automated tests, migrations, deployment-grade
configuration, backups, and appropriate operational validation.
