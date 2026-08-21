import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AeroDataBox Flight Explorer",
    page_icon="✈️",
    layout="wide"
)

# ============================================================
# MYSQL CONNECTION
# ============================================================

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="8861983221@MJ",
        database="flight_tracking_db"
    )


# ============================================================
# RUN SQL QUERY
# ============================================================

def run_query(query, params=None):

    conn = get_connection()

    try:
        df = pd.read_sql(query, conn, params=params)
        return df

    finally:
        conn.close()


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data(ttl=300)
def load_flights():

    return run_query("""
        SELECT *
        FROM flights
    """)


@st.cache_data(ttl=300)
def load_airports():

    return run_query("""
        SELECT *
        FROM airports_info
    """)


@st.cache_data(ttl=300)
def load_aircraft():

    return run_query("""
        SELECT *
        FROM aircrafts_info
    """)


@st.cache_data(ttl=300)
def load_delays():

    return run_query("""
        SELECT *
        FROM airport_delays
    """)


# ============================================================
# LOAD TABLES
# ============================================================

try:

    flights = load_flights()
    airports = load_airports()
    aircraft = load_aircraft()
    delays = load_delays()

except Exception as e:

    st.error("Unable to connect to MySQL database.")

    st.code(str(e))

    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("✈️ AeroDataBox")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "🔎 Flight Search",
        "🛫 Airport Explorer",
        "✈️ Aircraft Explorer",
        "📊 Delay Analysis",
        "🏆 Route Leaderboards",
        "🗺️ Airport Map"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if page == "🏠 Dashboard":

    st.title("✈️ AeroDataBox Flight Explorer")

    st.markdown(
        "### Aviation Analytics Dashboard"
    )

    st.divider()

    # --------------------------------------------------------
    # KPI CALCULATIONS
    # --------------------------------------------------------

    total_airports = len(airports)

    total_flights = len(flights)

    total_aircraft = len(aircraft)

    delayed_flights = len(
        flights[flights["status"] == "Delayed"]
    )

    cancelled_flights = len(
        flights[flights["status"] == "Canceled"]
    )

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "🏢 Airports",
        total_airports
    )

    col2.metric(
        "✈️ Flights",
        total_flights
    )

    col3.metric(
        "🛩️ Aircraft",
        total_aircraft
    )

    col4.metric(
        "⏱️ Delayed",
        delayed_flights
    )

    col5.metric(
        "❌ Cancelled",
        cancelled_flights
    )

    st.divider()

    # ========================================================
    # FLIGHTS BY STATUS
    # ========================================================

    st.subheader("Flight Status")

    status_df = (
        flights
        .groupby("status")
        .size()
        .reset_index(name="count")
    )

    fig = px.bar(
        status_df,
        x="status",
        y="count",
        title="Flights by Status",
        text="count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ========================================================
    # TOP AIRPORTS
    # ========================================================

    st.subheader("Top Airports by Flight Activity")

    airport_activity = pd.concat([
        flights["origin_icao"],
        flights["destination_icao"]
    ]).value_counts().reset_index()

    airport_activity.columns = [
        "icao_code",
        "flight_count"
    ]

    airport_activity = airport_activity.head(10)

    fig2 = px.bar(
        airport_activity,
        x="icao_code",
        y="flight_count",
        title="Top 10 Airports"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )


# ============================================================
# FLIGHT SEARCH
# ============================================================

elif page == "🔎 Flight Search":

    st.title("🔎 Search & Filter Flights")

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    search = st.text_input(
        "Search Flight Number or Airline"
    )

    # --------------------------------------------------------
    # FILTERS
    # --------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        status_options = [
            "All"
        ] + sorted(
            flights["status"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_status = st.selectbox(
            "Status",
            status_options
        )

    with col2:

        origins = [
            "All"
        ] + sorted(
            flights["origin_icao"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_origin = st.selectbox(
            "Origin",
            origins
        )

    with col3:

        destinations = [
            "All"
        ] + sorted(
            flights["destination_icao"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_destination = st.selectbox(
            "Destination",
            destinations
        )

    # --------------------------------------------------------
    # FILTER DATA
    # --------------------------------------------------------

    filtered = flights.copy()

    if search:

        filtered = filtered[
            filtered["flight_number"]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False
            )
            |
            filtered["airline_code"]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if selected_status != "All":

        filtered = filtered[
            filtered["status"] == selected_status
        ]

    if selected_origin != "All":

        filtered = filtered[
            filtered["origin_icao"] == selected_origin
        ]

    if selected_destination != "All":

        filtered = filtered[
            filtered["destination_icao"]
            == selected_destination
        ]

    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    st.write(
        f"### {len(filtered)} flights found"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------------

    csv = filtered.to_csv(
        index=False
    )

    st.download_button(
        "📥 Download CSV",
        csv,
        "filtered_flights.csv",
        "text/csv"
    )


# ============================================================
# AIRPORT EXPLORER
# ============================================================

elif page == "🛫 Airport Explorer":

    st.title("🛫 Airport Details")

    airport_options = (
        airports["icao_code"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_airport = st.selectbox(
        "Select Airport",
        sorted(airport_options)
    )

    airport = airports[
        airports["icao_code"]
        == selected_airport
    ]

    if not airport.empty:

        row = airport.iloc[0]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Airport",
            row["airport_name"]
        )

        col2.metric(
            "ICAO",
            row["icao_code"]
        )

        col3.metric(
            "IATA",
            row["iata_code"]
        )

        st.write(
            "**City:**",
            row["city"]
        )

        st.write(
            "**Country:**",
            row["country_name"]
        )

        st.write(
            "**Timezone:**",
            row["timezone"]
        )

        st.write(
            "**Latitude:**",
            row["latitude"]
        )

        st.write(
            "**Longitude:**",
            row["longitude"]
        )

        st.divider()

        # ----------------------------------------------------
        # DEPARTURES
        # ----------------------------------------------------

        st.subheader("🛫 Departures")

        departures = flights[
            flights["origin_icao"]
            == selected_airport
        ]

        st.dataframe(
            departures,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------------
        # ARRIVALS
        # ----------------------------------------------------

        st.subheader("🛬 Arrivals")

        arrivals = flights[
            flights["destination_icao"]
            == selected_airport
        ]

        st.dataframe(
            arrivals,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# AIRCRAFT EXPLORER
# ============================================================

elif page == "✈️ Aircraft Explorer":

    st.title("✈️ Aircraft Explorer")

    registrations = sorted(
        aircraft["registration"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_registration = st.selectbox(
        "Select Aircraft",
        registrations
    )

    selected_aircraft = aircraft[
        aircraft["registration"]
        == selected_registration
    ]

    if not selected_aircraft.empty:

        row = selected_aircraft.iloc[0]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Registration",
            row["registration"]
        )

        col2.metric(
            "Model",
            row["model"]
        )

        col3.metric(
            "Owner",
            row["owner"]
        )

        st.write(
            "**Manufacturer:**",
            row["manufacturer"]
        )

        st.write(
            "**ICAO Type Code:**",
            row["icao_type_code"]
        )

        st.divider()

        aircraft_flights = flights[
            flights["aircraft_registration"]
            == selected_registration
        ]

        st.subheader("Flight History")

        st.dataframe(
            aircraft_flights,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# DELAY ANALYSIS
# ============================================================

elif page == "📊 Delay Analysis":

    st.title("📊 Delay Analysis")

    # --------------------------------------------------------
    # DELAY SUMMARY
    # --------------------------------------------------------

    total_flights = len(flights)

    delayed = len(
        flights[
            flights["status"] == "Delayed"
        ]
    )

    cancelled = len(
        flights[
            flights["status"] == "Canceled"
        ]
    )

    delay_percentage = (
        delayed / total_flights * 100
        if total_flights > 0
        else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Flights",
        total_flights
    )

    col2.metric(
        "Delayed Flights",
        delayed
    )

    col3.metric(
        "Delay %",
        f"{delay_percentage:.2f}%"
    )

    st.divider()

    # --------------------------------------------------------
    # DELAYS BY AIRPORT
    # --------------------------------------------------------

    delay_analysis = run_query("""
        SELECT
            destination_icao,
            COUNT(*) AS total_arrivals,
            SUM(
                CASE
                    WHEN status = 'Delayed'
                    THEN 1
                    ELSE 0
                END
            ) AS delayed_flights,
            ROUND(
                SUM(
                    CASE
                        WHEN status = 'Delayed'
                        THEN 1
                        ELSE 0
                    END
                ) * 100.0 / COUNT(*),
                2
            ) AS delayed_percentage

        FROM flights

        GROUP BY destination_icao

        ORDER BY delayed_percentage DESC
    """)

    st.subheader(
        "Delay Percentage by Airport"
    )

    st.dataframe(
        delay_analysis,
        use_container_width=True,
        hide_index=True
    )

    if not delay_analysis.empty:

        fig = px.bar(
            delay_analysis,
            x="destination_icao",
            y="delayed_percentage",
            title="Delay Percentage by Airport"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# ROUTE LEADERBOARDS
# ============================================================

elif page == "🏆 Route Leaderboards":

    st.title("🏆 Route Leaderboards")

    # --------------------------------------------------------
    # BUSIEST ROUTES
    # --------------------------------------------------------

    st.subheader("🔥 Busiest Routes")

    busiest_routes = run_query("""
        SELECT
            origin_icao,
            destination_icao,
            COUNT(*) AS total_flights

        FROM flights

        GROUP BY
            origin_icao,
            destination_icao

        ORDER BY total_flights DESC

        LIMIT 10
    """)

    st.dataframe(
        busiest_routes,
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        busiest_routes,
        x="total_flights",
        y="origin_icao",
        color="destination_icao",
        orientation="h",
        title="Top 10 Busiest Routes"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------------------------------
    # MOST DELAYED AIRPORTS
    # --------------------------------------------------------

    st.subheader(
        "⚠️ Most Delayed Airports"
    )

    delayed_airports = run_query("""
        SELECT
            destination_icao,
            COUNT(*) AS delayed_flights

        FROM flights

        WHERE status = 'Delayed'

        GROUP BY destination_icao

        ORDER BY delayed_flights DESC
    """)

    st.dataframe(
        delayed_airports,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# AIRPORT MAP
# ============================================================

elif page == "🗺️ Airport Map":

    st.title("🗺️ Airport Network")

    map_data = airports[
        [
            "airport_name",
            "city",
            "latitude",
            "longitude"
        ]
    ].copy()

    map_data = map_data.dropna(
        subset=[
            "latitude",
            "longitude"
        ]
    )

    st.map(
        map_data[
            ["latitude", "longitude"]
        ]
    )

    st.subheader("Airport Locations")

    st.dataframe(
        map_data,
        use_container_width=True,
        hide_index=True
    )