import os

import requests
from requests import RequestException

BASE_URL = os.getenv("SKYLOG_API_URL", "http://127.0.0.1:8000").rstrip("/")


class OfflineResponse:
    status_code = 503
    text = "SkyLog API is unavailable. Start the backend and try again."
    content = b""

    def json(self):
        return {}


def request(method, path, token=None, **kwargs):
    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        return requests.request(
            method,
            f"{BASE_URL}{path}",
            headers=headers,
            timeout=10,
            **kwargs,
        )
    except RequestException:
        return OfflineResponse()


def login(email, password):
    return request("POST", "/api/auth/login", json={"email": email, "password": password})


def register(name, email, password):
    return request(
        "POST",
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )


def get_dashboard(token):
    return request("GET", "/api/dashboard/", token=token)


def get_aircraft(token):
    return request("GET", "/api/aircraft/", token=token)


def create_aircraft(token, aircraft):
    return request("POST", "/api/aircraft/", token=token, json=aircraft)


def update_aircraft(token, aircraft_id, aircraft):
    return request("PUT", f"/api/aircraft/{aircraft_id}", token=token, json=aircraft)


def delete_aircraft(token, aircraft_id):
    return request("DELETE", f"/api/aircraft/{aircraft_id}", token=token)


def get_flights(token, page=1, size=100):
    return request("GET", "/api/flights/", token=token, params={"page": page, "size": size})


def create_flight(token, flight):
    return request("POST", "/api/flights/", token=token, json=flight)


def delete_flight(token, flight_id):
    return request("DELETE", f"/api/flights/{flight_id}", token=token)


def export_csv(token):
    return request("GET", "/api/reports/export/csv", token=token)


def get_statistics(token):
    return request("GET", "/api/reports/statistics", token=token)
