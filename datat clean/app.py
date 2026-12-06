
import streamlit as st
import pandas as pd

# PAGE SETTINGS
st.set_page_config(
    page_title="Sahulat Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# CUSTOM DESIGN
st.markdown("""
<style>
.stApp {
    background-color: #F3F6FA;
    color: #243247;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3, h4 {
    color: #172B4D !important;
}

p, label {
    color: #34445B;
}

[data-testid="stSidebar"] {
    background-color: #172B4D;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #D5DEEA !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] div {
    color: #172B4D;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E0E7F0;
    box-shadow: 0 2px 8px rgba(20, 40, 70, 0.06);
}

[data-testid="stMetricLabel"] {
    color: #52647C !important;
}

[data-testid="stMetricValue"] {
    color: #172B4D !important;
}

.stDataFrame {
    background-color: #FFFFFF;
    border-radius: 10px;
}

hr {
    border-color: #DCE4EF;
}
</style>
""", unsafe_allow_html=True)


# LOAD DATA
try:
    bookings = pd.read_csv("bookings_cleaned.csv")
    customers = pd.read_csv("customers_cleaned.csv")
    payments = pd.read_csv("payments_cleaned.csv")

except FileNotFoundError as e:
    st.error(f"File not found: {e.filename}")
    st.info("Keep all three cleaned CSV files in the same folder as app.py.")
    st.stop()


# STANDARDIZE COLUMN NAMES
for df in [bookings, customers, payments]:
    df.columns = (
        df.columns.astype(str)
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )


# FIND COLUMNS
def find_column(df, candidates):
    for name in candidates:
        if name in df.columns:
            return name

    for col in df.columns:
        for name in candidates:
            if name in col:
                return col

    return None


area_col = find_column(bookings, ["area", "location"])
status_col = find_column(bookings, ["booking_status", "status"])

payment_col = find_column(
    payments,
    [
        "payment_method",
        "payment_mode",
        "payment_type",
        "payment_channel",
        "method",
        "mode"
    ]
)

price_col = find_column(
    bookings,
    ["quoted_price_pkr", "price"]
)


# HEADER
st.title("📊 Sahulat Analytics Dashboard")

st.markdown(
    "### FemHack 2026 | AI & Data Science Basic Batch 16"
)

st.caption("Data Cleaning Track | Project Analytics Dashboard")

st.divider()


# SIDEBAR FILTERS
st.sidebar.title("⚙️ Dashboard Filters")
st.sidebar.write("Select filters to explore the data.")

if area_col:
    area_options = sorted(
        bookings[area_col].dropna().astype(str).unique()
    )
    selected_area = st.sidebar.selectbox(
        "📍 Select Area",
        ["All Areas"] + area_options
    )
else:
    selected_area = "All Areas"
    st.sidebar.warning("Area column not found.")

if status_col:
    status_options = sorted(
        bookings[status_col].dropna().astype(str).unique()
    )
    selected_status = st.sidebar.selectbox(
        "📋 Booking Status",
        ["All Statuses"] + status_options
    )
else:
    selected_status = "All Statuses"
    st.sidebar.warning("Status column not found.")

if payment_col:
    method_options = sorted(
        payments[payment_col].dropna().astype(str).unique()
    )
    selected_method = st.sidebar.selectbox(
        "💳 Payment Method",
        ["All Payment Methods"] + method_options
    )
else:
    selected_method = "All Payment Methods"
    st.sidebar.warning("Payment method column not found.")


# APPLY FILTERS
filtered_bookings = bookings.copy()
filtered_payments = payments.copy()

if area_col and selected_area != "All Areas":
    filtered_bookings = filtered_bookings[
        filtered_bookings[area_col].astype(str) == selected_area
    ]

if status_col and selected_status != "All Statuses":
    filtered_bookings = filtered_bookings[
        filtered_bookings[status_col].astype(str) == selected_status
    ]

if payment_col and selected_method != "All Payment Methods":
    filtered_payments = filtered_payments[
        filtered_payments[payment_col].astype(str) == selected_method
    ]


# KPI CARDS
st.subheader("📌 Project Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Bookings",
    f"{len(filtered_bookings):,}"
)

col2.metric(
    "Total Customers",
    f"{len(customers):,}"
)

col3.metric(
    "Total Payments",
    f"{len(filtered_payments):,}"
)

if price_col:
    total_value = pd.to_numeric(
        filtered_bookings[price_col],
        errors="coerce"
    ).sum()

    col4.metric(
        "Quoted Booking Value",
        f"PKR {total_value:,.0f}"
    )
else:
    col4.metric(
        "Total Areas",
        filtered_bookings[area_col].nunique()
        if area_col else "N/A"
    )


st.divider()


# CHARTS
st.subheader("📈 Data Visualizations")

left_chart, right_chart = st.columns(2)

with left_chart:
    st.markdown("#### Booking Status")

    if status_col:
        status_data = filtered_bookings[status_col].value_counts()
        st.bar_chart(status_data)
    else:
        st.warning("Booking status column not found.")

with right_chart:
    st.markdown("#### Bookings by Area")

    if area_col:
        area_data = filtered_bookings[area_col].value_counts()
        st.bar_chart(area_data)
    else:
        st.warning("Area column not found.")


st.divider()

st.markdown("#### 💳 Payment Methods Distribution")

if payment_col:
    payment_data = filtered_payments[payment_col].value_counts()
    st.bar_chart(payment_data)
else:
    st.warning("Payment method column not detected.")
    st.write("Available columns:", payments.columns.tolist())


st.divider()


# DATA TABLES
st.subheader("📁 Cleaned Datasets")

tab1, tab2, tab3 = st.tabs([
    "Bookings Data",
    "Customers Data",
    "Payments Data"
])

with tab1:
    st.write("Total Rows:", len(filtered_bookings))
    st.dataframe(
        filtered_bookings,
        use_container_width=True
    )

with tab2:
    st.write("Total Rows:", len(customers))
    st.dataframe(
        customers,
        use_container_width=True
    )

with tab3:
    st.write("Total Rows:", len(filtered_payments))
    st.dataframe(
        filtered_payments,
        use_container_width=True
    )


st.divider()


# DATA QUALITY SUMMARY
st.subheader("✅ Data Quality Summary")

quality = pd.DataFrame({
    "Dataset": [
        "Bookings",
        "Customers",
        "Payments"
    ],
    "Total Rows": [
        len(bookings),
        len(customers),
        len(payments)
    ],
    "Missing Values": [
        bookings.isnull().sum().sum(),
        customers.isnull().sum().sum(),
        payments.isnull().sum().sum()
    ],
    "Duplicate Rows": [
        bookings.duplicated().sum(),
        customers.duplicated().sum(),
        payments.duplicated().sum()
    ]
})

st.dataframe(
    quality,
    use_container_width=True,
    hide_index=True
)

st.success("Dashboard Loaded Successfully!")

st.caption(
    "FemHack 2026 × Sahulat | Data Cleaning Track"
)