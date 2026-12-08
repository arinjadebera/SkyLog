from pathlib import Path
import sys

import pandas as pd
import streamlit as st

FRONTEND_DIR = Path(__file__).resolve().parent
if str(FRONTEND_DIR) not in sys.path:
    sys.path.insert(0, str(FRONTEND_DIR))

from services.api import (
    create_aircraft,
    create_flight,
    delete_aircraft,
    delete_flight,
    export_csv,
    get_aircraft,
    get_dashboard,
    get_flights,
    get_statistics,
    login,
    register,
    update_aircraft,
)

st.set_page_config(
    page_title="SkyLog",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css():
    return (FRONTEND_DIR / "assets" / "style.css").read_text(encoding="utf-8")


st.markdown(f"<style>{load_css()}</style>", unsafe_allow_html=True)


def api_error(response, fallback="Unable to complete the request."):
    if response.status_code == 503:
        st.error(response.text)
        return
    try:
        detail = response.json().get("detail")
    except Exception:
        detail = None
    st.error(detail or fallback)


def require_success(response, success_message=None, success_status=(200, 201)):
    if response.status_code not in success_status:
        api_error(response)
        return False
    if success_message:
        st.success(success_message)
    return True


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


if not st.session_state.logged_in:
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] { display: none; }
        [data-testid="collapsedControl"] { display: none; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown(
            '<div class="brand-panel"><div class="brand-mark">S</div>'
            '<h1>SkyLog</h1><p>Electronic Flight Logbook</p>'
            '<div class="brand-copy">Record every flight, monitor totals, '
            "and export a clean pilot logbook.</div></div>",
            unsafe_allow_html=True,
        )
    with right:
            with st.container(key="auth-panel"):
                auth_tab = st.radio(
                    "Account",
                    ["Login", "Create account"],
                    horizontal=True,
                    label_visibility="collapsed",
                )

                if auth_tab == "Login":
                    st.subheader("Welcome back")
                    st.caption("Sign in to your flight logbook")
                    with st.form("login_form"):
                        email = st.text_input("Email", placeholder="pilot@example.com")
                        password = st.text_input("Password", type="password")
                        submitted = st.form_submit_button(
                            "Sign in", use_container_width=True
                        )
                    if submitted:
                        if not email or not password:
                            st.error("Enter both email and password.")
                        else:
                            response = login(email.strip(), password)
                            if require_success(response):
                                st.session_state.token = response.json()["access_token"]
                                st.session_state.logged_in = True
                                st.rerun()
                else:
                    st.subheader("Create account")
                    st.caption("Set up your pilot profile")
                    with st.form("register_form"):
                        name = st.text_input("Name", placeholder="First and last name")
                        email = st.text_input("Email", placeholder="pilot@example.com")
                        password = st.text_input("Password", type="password")
                        submitted = st.form_submit_button(
                            "Create account", use_container_width=True
                        )
                    if submitted:
                        if len(name.strip()) < 2:
                            st.error("Name must contain at least 2 characters.")
                        elif len(password) < 8:
                            st.error("Password must contain at least 8 characters.")
                        else:
                            response = register(name.strip(), email.strip(), password)
                            if require_success(
                                response,
                                "Account created. You can now sign in.",
                                (200, 201),
                            ):
                                st.session_state.auth_register_success = True
    st.stop()


with st.sidebar:
    st.markdown(
        '<div class="sidebar-brand"><span class="brand-mark small">S</span>'
        "<div><strong>SkyLog</strong><small>Flight operations</small></div></div>",
        unsafe_allow_html=True,
    )
    st.divider()
    page = st.radio(
        "Navigation",
        ["Dashboard", "Aircraft", "Flights", "Reports"],
        label_visibility="collapsed",
    )
    st.divider()
    if st.button("Sign out", use_container_width=True):
        st.session_state.clear()
        st.rerun()


token = st.session_state.token


if page == "Dashboard":
    st.title("Dashboard")
    st.caption("A snapshot of your flight activity")
    response = get_dashboard(token)
    if response.status_code != 200:
        api_error(response, "Unable to load dashboard.")
    else:
        data = response.json()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Flights", data["total_flights"])
        c2.metric("Flight hours", f"{float(data['total_hours']):.1f}")
        c3.metric("Landings", data["total_landings"])
        c4.metric("Aircraft", data["aircraft_owned"])
        st.divider()
        st.subheader("Recent flights")
        recent = data.get("recent_flights", [])
        if not recent:
            st.info("No flights have been logged yet.")
        else:
            df = pd.DataFrame(
                [
                    {
                        "Date": flight["flight_date"],
                        "Departure": flight["departure_airport"],
                        "Arrival": flight["arrival_airport"],
                        "Hours": flight["flight_time"],
                        "Landings": flight["landings"],
                    }
                    for flight in recent
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)


elif page == "Aircraft":
    st.title("Aircraft")
    st.caption("Manage the aircraft in your logbook")

    with st.expander("Add aircraft", expanded=True):
        with st.form("add_aircraft"):
            c1, c2 = st.columns(2)
            with c1:
                registration = st.text_input("Registration")
                manufacturer = st.text_input("Manufacturer")
                model = st.text_input("Model")
            with c2:
                aircraft_type = st.selectbox(
                    "Aircraft type",
                    ["Single Engine", "Multi Engine", "Helicopter", "Jet"],
                )
                engine_type = st.selectbox(
                    "Engine type", ["Piston", "Turboprop", "Jet"]
                )
            submitted = st.form_submit_button("Add aircraft")
        if submitted:
            if not all([registration.strip(), manufacturer.strip(), model.strip()]):
                st.error("Complete all aircraft fields.")
            else:
                response = create_aircraft(
                    token,
                    {
                        "registration": registration.strip(),
                        "manufacturer": manufacturer.strip(),
                        "model": model.strip(),
                        "aircraft_type": aircraft_type,
                        "engine_type": engine_type,
                    },
                )
                if require_success(response, "Aircraft added.", (200, 201)):
                    st.rerun()

    st.divider()
    st.subheader("Fleet")
    response = get_aircraft(token)
    if response.status_code != 200:
        api_error(response, "Unable to load aircraft.")
    else:
        aircraft_list = response.json()
        if not aircraft_list:
            st.info("No aircraft added.")
        for aircraft in aircraft_list:
            with st.container(
                border=True, key=f"aircraft-card-{aircraft['aircraft_id']}"
            ):
                c1, c2 = st.columns([5, 1])
                with c1:
                    st.markdown(f"### {aircraft['registration']}")
                    st.caption(
                        f"{aircraft['manufacturer']} {aircraft['model']} "
                        f"- {aircraft['aircraft_type']} / {aircraft['engine_type']}"
                    )
                with c2:
                    if st.button("Delete", key=f"delete_aircraft_{aircraft['aircraft_id']}"):
                        response = delete_aircraft(token, aircraft["aircraft_id"])
                        if require_success(response, "Aircraft deleted."):
                            st.rerun()

                with st.expander("Edit aircraft"):
                    with st.form(f"edit_aircraft_{aircraft['aircraft_id']}"):
                        registration = st.text_input(
                            "Registration", value=aircraft["registration"]
                        )
                        manufacturer = st.text_input(
                            "Manufacturer", value=aircraft["manufacturer"]
                        )
                        model = st.text_input("Model", value=aircraft["model"])
                        aircraft_type = st.selectbox(
                            "Aircraft type",
                            ["Single Engine", "Multi Engine", "Helicopter", "Jet"],
                            index=["Single Engine", "Multi Engine", "Helicopter", "Jet"].index(
                                aircraft["aircraft_type"]
                            ),
                        )
                        engine_type = st.selectbox(
                            "Engine type",
                            ["Piston", "Turboprop", "Jet"],
                            index=["Piston", "Turboprop", "Jet"].index(
                                aircraft["engine_type"]
                            ),
                        )
                        submitted = st.form_submit_button("Save changes")
                    if submitted:
                        response = update_aircraft(
                            token,
                            aircraft["aircraft_id"],
                            {
                                "registration": registration,
                                "manufacturer": manufacturer,
                                "model": model,
                                "aircraft_type": aircraft_type,
                                "engine_type": engine_type,
                            },
                        )
                        if require_success(response, "Aircraft updated."):
                            st.rerun()


elif page == "Flights":
    st.title("Flights")
    st.caption("Record and review your flight log")

    aircraft_response = get_aircraft(token)
    if aircraft_response.status_code != 200:
        api_error(aircraft_response, "Unable to load aircraft.")
    else:
        aircraft_list = aircraft_response.json()
        if not aircraft_list:
            st.warning("Add an aircraft before logging a flight.")
        else:
            with st.expander("Log a flight", expanded=True):
                with st.form("add_flight"):
                    aircraft_options = {
                        f"{item['registration']} - {item['manufacturer']} {item['model']}": item[
                            "aircraft_id"
                        ]
                        for item in aircraft_list
                    }
                    selected = st.selectbox("Aircraft", list(aircraft_options.keys()))
                    flight_date = st.date_input("Flight date")
                    c1, c2 = st.columns(2)
                    with c1:
                        departure = st.text_input("Departure airport")
                        flight_time = st.number_input(
                            "Flight time (hours)", min_value=0.1, max_value=24.0, value=1.0, step=0.1
                        )
                    with c2:
                        arrival = st.text_input("Arrival airport")
                        landings = st.number_input(
                            "Landings", min_value=0, max_value=100, value=1, step=1
                        )
                    day_night = st.selectbox(
                        "Operation", ["Day", "Night", "Day/Night"]
                    )
                    remarks = st.text_area("Remarks", placeholder="Optional notes")
                    submitted = st.form_submit_button("Save flight")
                if submitted:
                    if len(departure.strip()) < 3 or len(arrival.strip()) < 3:
                        st.error("Enter valid departure and arrival airports.")
                    else:
                        response = create_flight(
                            token,
                            {
                                "aircraft_id": aircraft_options[selected],
                                "flight_date": str(flight_date),
                                "departure_airport": departure.strip().upper(),
                                "arrival_airport": arrival.strip().upper(),
                                "flight_time": float(flight_time),
                                "landings": int(landings),
                                "day_night": day_night,
                                "remarks": remarks.strip() or None,
                            },
                        )
                        if require_success(response, "Flight logged.", (200, 201)):
                            st.rerun()

    st.divider()
    st.subheader("Flight log")
    response = get_flights(token)
    if response.status_code != 200:
        api_error(response, "Unable to load flights.")
    else:
        flights = response.json()["flights"]
        if not flights:
            st.info("No flights logged.")
        else:
            aircraft_names = {
                item["aircraft_id"]: item["registration"] for item in aircraft_list
            }
            df = pd.DataFrame(
                [
                    {
                        "Date": flight["flight_date"],
                        "Aircraft": aircraft_names.get(flight["aircraft_id"], "Unknown"),
                        "Route": f"{flight['departure_airport']} - {flight['arrival_airport']}",
                        "Hours": flight["flight_time"],
                        "Landings": flight["landings"],
                        "Operation": flight["day_night"],
                    }
                    for flight in flights
                ]
            )
            with st.container(border=True, key="flight-log-card"):
                st.dataframe(df, use_container_width=True, hide_index=True)
                for flight in flights:
                    if st.button(
                        "Delete flight",
                        key=f"delete_flight_{flight['flight_id']}",
                    ):
                        response = delete_flight(token, flight["flight_id"])
                        if require_success(response, "Flight deleted."):
                            st.rerun()


elif page == "Reports":
    st.title("Reports")
    st.caption("Flight totals and logbook export")

    response = get_statistics(token)
    if response.status_code != 200:
        api_error(response, "Unable to load statistics.")
    else:
        data = response.json()
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            with st.container(border=True, key="report-total-flights"):
                st.metric("Total flights", data["total_flights"])
        with c2:
            with st.container(border=True, key="report-total-hours"):
                st.metric("Total hours", f"{float(data['total_hours']):.1f}")
        with c3:
            with st.container(border=True, key="report-total-landings"):
                st.metric("Total landings", data["total_landings"])
        with c4:
            with st.container(border=True, key="report-average-flight"):
                st.metric("Average flight", f"{float(data['average_flight_time']):.1f}")

        st.divider()
        c1, c2 = st.columns(2)
        with c1:
            with st.container(border=True, key="report-longest-flight"):
                st.metric("Longest flight", f"{float(data['longest_flight']):.1f} hr")
        with c2:
            with st.container(border=True, key="report-average-performance"):
                st.metric("Average flight", f"{float(data['average_flight_time']):.1f} hr")

        st.divider()
        st.subheader("Export")
        st.caption("Download all flights in CSV format.")
        if st.button("Generate CSV"):
            csv_response = export_csv(token)
            if csv_response.status_code == 200:
                st.download_button(
                    "Download flight_log.csv",
                    data=csv_response.content,
                    file_name="flight_log.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            else:
                api_error(csv_response, "Unable to generate the export.")
