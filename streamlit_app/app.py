from pathlib import Path
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Olist | Business Intelligence", page_icon="◈", layout="wide")

DB_PATH = Path("/app/warehouse/olist.duckdb")
NAVY = "#0B1220"
PANEL = "#111C2E"
BORDER = "#26364D"
TEXT = "#E8EEF7"
MUTED = "#91A0B5"
BLUE = "#4EA5FF"
CYAN = "#35D0BA"
GOLD = "#F5B84B"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp { background: #0B1220; color: #E8EEF7; }
[data-testid="stHeader"] { background: rgba(11,18,32,.92); }
[data-testid="stSidebar"] { background: #0E1727; border-right: 1px solid #26364D; }
.block-container { max-width: 1540px; padding: 1.35rem 2.2rem 3rem; }
h1,h2,h3 { color: #F5F8FC; letter-spacing: -.035em; }
h1 { font-size: 2.15rem !important; font-weight: 800 !important; }
h2 { font-size: 1.25rem !important; font-weight: 700 !important; }
p, label, .stCaption { color: #A7B4C7; }
div[data-testid="stMetric"] {
  background: linear-gradient(145deg,#142238,#101A2B);
  border: 1px solid #2A3B54; border-radius: 13px;
  padding: 17px 18px; min-height: 112px;
}
div[data-testid="stMetricLabel"] { color:#9EADC1; font-size:.82rem; font-weight:600; }
div[data-testid="stMetricValue"] { color:#F5F8FC; font-size:1.55rem; font-weight:750; }
div[data-testid="stMetricDelta"] { font-size:.78rem; }
.stSelectbox div[data-baseweb="select"] > div, .stMultiSelect div[data-baseweb="select"] > div {
  background:#111C2E; border-color:#2A3B54;
}
div[data-testid="stDataFrame"] { border:1px solid #26364D; border-radius:10px; overflow:hidden; }
hr { border-color:#26364D; }
section[data-testid="stSidebar"] .stRadio label { padding: .38rem .25rem; }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#91A0B5; }
#MainMenu, footer { visibility:hidden; }
.hero {
  background: linear-gradient(110deg, #142943 0%, #102039 55%, #132B3B 100%);
  border:1px solid #2B4563; border-radius:16px; padding:22px 25px; margin-bottom:20px;
}
.hero-kicker { color:#77B9FF; font-size:.72rem; font-weight:800; letter-spacing:.15em; text-transform:uppercase; }
.hero-title { color:#F5F8FC; font-size:1.75rem; font-weight:800; margin-top:5px; }
.hero-sub { color:#A9B8CC; font-size:.92rem; margin-top:5px; }
.section-note { color:#91A0B5; font-size:.82rem; margin-top:-8px; margin-bottom:14px; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def db():
    if not DB_PATH.exists():
        return None
    return duckdb.connect(str(DB_PATH), read_only=True)

con = db()
if con is None:
    st.error("Warehouse not found: /app/warehouse/olist.duckdb")
    st.stop()

@st.cache_data(ttl=120)
def get_tables():
    return con.execute("SHOW TABLES").fetchdf()["name"].tolist()

TABLES = get_tables()

def exists(name):
    return name in TABLES

def cols(table):
    if not exists(table):
        return []
    return [r[0] for r in con.execute(f'DESCRIBE SELECT * FROM "{table}"').fetchall()]

@st.cache_data(ttl=120)
def load(table):
    if not exists(table):
        return pd.DataFrame()
    return con.execute(f'SELECT * FROM "{table}"').fetchdf()

def find_col(names, candidates):
    lookup = {str(c).lower(): c for c in names}
    for candidate in candidates:
        if candidate.lower() in lookup:
            return lookup[candidate.lower()]
    for candidate in candidates:
        hits = [c for c in names if candidate.lower() in str(c).lower()]
        if hits:
            return hits[0]
    return None

def numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce") if col and col in df.columns else pd.Series(dtype=float)

def compact_money(x):
    if pd.isna(x): return "—"
    x = float(x)
    if abs(x) >= 1_000_000: return f"R$ {x/1_000_000:,.2f}M"
    if abs(x) >= 1_000: return f"R$ {x/1_000:,.1f}K"
    return f"R$ {x:,.2f}"

def compact_num(x):
    if pd.isna(x): return "—"
    return f"{float(x):,.0f}"

def chart_layout(fig, height=370):
    fig.update_layout(
        template="plotly_dark", height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=TEXT, size=12),
        margin=dict(l=28,r=28,t=92,b=62),
        title=dict(font=dict(size=15, color=TEXT), x=0.02, xanchor="left", y=0.98),
        hoverlabel=dict(bgcolor="#17263B", font_color=TEXT),
    )
    if fig.layout.legend.y is None:
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.10, x=0))
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#26364D", zerolinecolor=BORDER, tickfont=dict(color=MUTED))
    return fig

def date_sorted(df, date_col):
    out = df.copy()
    parsed = pd.to_datetime(out[date_col], errors="coerce")
    if parsed.notna().any():
        out["_sort_date"] = parsed
        out = out.sort_values("_sort_date", kind="stable")
        # Keep a real datetime axis so Plotly can space months chronologically.
        out[date_col] = out["_sort_date"]
        out = out.drop(columns="_sort_date")
    else:
        out = out.sort_values(date_col, key=lambda s: s.astype(str), kind="stable")
    return out

def readable_label(name):
    labels = {
        "purchase_month": "Purchase month", "order_month": "Order month", "month_start": "Month",
        "seller_performance_segment": "Seller performance segment", "seller_segment": "Seller segment",
        "product_revenue": "Product revenue (BRL)", "freight_revenue": "Freight revenue (BRL)",
        "total_customer_payments": "Customer payments (BRL)", "total_orders": "Orders",
        "delivered_orders": "Delivered orders", "average_order_value": "Average order value (BRL)",
        "avg_delivery_days": "Average delivery time (days)", "avg_review_score": "Average review score",
        "positive_rate": "Positive review share", "negative_rate": "Negative review share",
    }
    return labels.get(str(name).lower(), str(name).replace("_", " ").strip().title())

def apply_date_filter(df, date_col, start_date, end_date):
    if df.empty or not date_col or date_col not in df.columns:
        return df.copy()
    out = df.copy()
    parsed = pd.to_datetime(out[date_col], errors="coerce")
    mask = parsed.notna() & (parsed.dt.date >= start_date) & (parsed.dt.date <= end_date)
    return out.loc[mask].copy()

def period_delta(df, date_col, metric_col, start_date, end_date, aggregation="sum"):
    if df.empty or not date_col or not metric_col:
        return None
    dates = pd.to_datetime(df[date_col], errors="coerce")
    vals = pd.to_numeric(df[metric_col], errors="coerce")
    current_mask = dates.notna() & (dates.dt.date >= start_date) & (dates.dt.date <= end_date)
    duration = max((end_date - start_date).days + 1, 1)
    prev_end = start_date - pd.Timedelta(days=1)
    prev_start = prev_end - pd.Timedelta(days=duration - 1)
    prev_mask = dates.notna() & (dates.dt.date >= prev_start) & (dates.dt.date <= prev_end)
    current = vals[current_mask].sum() if aggregation == "sum" else vals[current_mask].mean()
    previous = vals[prev_mask].sum() if aggregation == "sum" else vals[prev_mask].mean()
    if pd.isna(current) or pd.isna(previous) or previous == 0:
        return None
    return (current - previous) / abs(previous) * 100

def metric_delta_text(value):
    return f"{value:+.1f}% vs prev" if value is not None else None

def page_header(kicker, title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="hero-kicker">{kicker}</div>'
        f'<div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div></div>',
        unsafe_allow_html=True
    )

def business_table(df):
    """Return a display-only copy with business-friendly column labels."""
    out = df.copy()
    out.columns = [readable_label(c) for c in out.columns]
    return out

def show_df(df, height=380):
    if df.empty:
        st.info("No data available for this view.")
    else:
        st.dataframe(business_table(df), use_container_width=True, hide_index=True, height=height)

def short_id(value):
    value = str(value)
    return value if len(value) <= 13 else f"{value[:6]}…{value[-4:]}"

def month_axis(fig, date_col, nticks=8):
    fig.update_xaxes(title_text="Month", tickangle=0, nticks=nticks,
                     tickformat="%b %Y", automargin=True, ticklabeloverflow="allow")
    fig.update_layout(margin=dict(l=28, r=34, t=105, b=62))
    return fig

sales_raw = load("mart_sales_performance")
customer_raw = load("mart_customer_analytics")
seller_raw = load("mart_seller_performance")
delivery_raw = load("mart_delivery_analytics")
review_raw = load("mart_review_analytics")

# Shared reporting-period filter. Applied only where the selected mart has a usable date/month field.
sales_date_col = find_col(list(sales_raw.columns), ["month_start", "order_month", "purchase_month", "month", "period"])
if sales_date_col and not sales_raw.empty:
    sales_dates = pd.to_datetime(sales_raw[sales_date_col], errors="coerce").dropna()
else:
    sales_dates = pd.Series(dtype="datetime64[ns]")
if not sales_dates.empty:
    min_date, max_date = sales_dates.min().date(), sales_dates.max().date()
    st.sidebar.markdown("**REPORTING PERIOD**")
    selected_dates = st.sidebar.date_input("From / To", value=(min_date, max_date), min_value=min_date, max_value=max_date, key="global_period")
    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date, end_date = min_date, max_date
else:
    start_date, end_date = pd.Timestamp("1900-01-01").date(), pd.Timestamp("2100-12-31").date()
    st.sidebar.caption("Reporting period unavailable: no date field detected.")

sales = apply_date_filter(sales_raw, sales_date_col, start_date, end_date)
delivery_date_col = find_col(list(delivery_raw.columns), ["month_start", "order_month", "purchase_month", "month", "period"])
review_date_col = find_col(list(review_raw.columns), ["month_start", "review_month", "purchase_month", "month", "period"])
delivery = apply_date_filter(delivery_raw, delivery_date_col, start_date, end_date)
review = apply_date_filter(review_raw, review_date_col, start_date, end_date)
customer_date_col = find_col(list(customer_raw.columns), ["month_start", "order_month", "purchase_month", "month", "period"])
seller_date_col = find_col(list(seller_raw.columns), ["month_start", "order_month", "purchase_month", "month", "period"])
customer = apply_date_filter(customer_raw, customer_date_col, start_date, end_date)
seller = apply_date_filter(seller_raw, seller_date_col, start_date, end_date)

st.sidebar.markdown("## ◈ OLIST")
st.sidebar.caption("BRAZILIAN E-COMMERCE · BI")
st.sidebar.divider()
pages = {
    "Executive Overview": "01",
    "Sales Performance": "02",
    "Customer Analytics": "03",
    "Seller Performance": "04",
    "Delivery Operations": "05",
    "Review Intelligence": "06",
    "Data Explorer": "07",
}
selection = st.sidebar.radio("WORKSPACE", list(pages), format_func=lambda x: f"{pages[x]}   {x}")
st.sidebar.divider()
st.sidebar.markdown("**DATA PLATFORM**")
st.sidebar.caption("DuckDB Warehouse  ·  dbt Models")
st.sidebar.caption("Olist End-to-End Analytics")
st.sidebar.markdown("---")
st.sidebar.caption("ANALYTICS PORTFOLIO")
st.sidebar.markdown("**DA.HEMA**")

# Executive Overview
if selection == "Executive Overview":
    page_header("EXECUTIVE BRIEFING", "Olist Business Overview", "A decision-focused view of marketplace performance, customer activity and operational outcomes.")
    sc = list(sales.columns)
    order_c = find_col(sc, ["total_orders"])
    revenue_c = find_col(sc, ["product_revenue"])
    pay_c = find_col(sc, ["total_customer_payments"])
    delivered_c = find_col(sc, ["delivered_orders"])
    aov_c = find_col(sc, ["average_order_value"])
    total_orders = numeric(sales, order_c).sum() if order_c and not sales.empty else float("nan")
    total_revenue = numeric(sales, revenue_c).sum() if revenue_c and not sales.empty else float("nan")
    total_payments = numeric(sales, pay_c).sum() if pay_c and not sales.empty else float("nan")
    total_delivered = numeric(sales, delivered_c).sum() if delivered_c and not sales.empty else float("nan")
    avg_aov = numeric(sales, aov_c).mean() if aov_c and not sales.empty else float("nan")
    # Period-over-period badges are computed from actual monthly mart rows; unavailable comparisons are omitted.
    orders_delta = period_delta(sales_raw, sales_date_col, order_c, start_date, end_date, "sum")
    revenue_delta = period_delta(sales_raw, sales_date_col, revenue_c, start_date, end_date, "sum")
    payments_delta = period_delta(sales_raw, sales_date_col, pay_c, start_date, end_date, "sum")
    delivered_delta = period_delta(sales_raw, sales_date_col, delivered_c, start_date, end_date, "sum")
    aov_delta = period_delta(sales_raw, sales_date_col, aov_c, start_date, end_date, "mean")
    k = st.columns(5, gap="small")
    with k[0]: st.metric("TOTAL ORDERS", compact_num(total_orders), delta=metric_delta_text(orders_delta), help="Order count in the selected reporting period. Change compares with the immediately preceding period of equal length.")
    with k[1]: st.metric("PRODUCT REVENUE", compact_money(total_revenue), delta=metric_delta_text(revenue_delta), help=f"Full value: R$ {total_revenue:,.2f}. Item price value; freight excluded.")
    with k[2]: st.metric("CUSTOMER PAYMENTS", compact_money(total_payments), delta=metric_delta_text(payments_delta), help=f"Full value: R$ {total_payments:,.2f}. Payment value is distinct from product revenue.")
    with k[3]: st.metric("DELIVERED ORDERS", compact_num(total_delivered), delta=metric_delta_text(delivered_delta), help="Delivered order count in the selected reporting period.")
    with k[4]: st.metric("AVG. ORDER VALUE", compact_money(avg_aov), delta=metric_delta_text(aov_delta), help=f"Full value: R$ {avg_aov:,.2f}. Average of monthly mart AOV values in the selected period.")
    st.markdown("")
    left, right = st.columns([1.65, 1])
    month_c = find_col(sc, ["month_start", "order_month", "month", "period"])
    if month_c and revenue_c and not sales.empty:
        trend = date_sorted(sales[[month_c, revenue_c]].dropna(), month_c)
        trend[revenue_c] = pd.to_numeric(trend[revenue_c], errors="coerce")
        with left:
            fig = px.bar(trend, x=month_c, y=revenue_c, title="Monthly product revenue", color_discrete_sequence=[BLUE])
            fig.update_traces(marker_line_width=0, hovertemplate="%{x}<br>Revenue: R$ %{y:,.2f}<extra></extra>")
            fig.update_layout(xaxis_title="Month", yaxis_title="Product revenue (BRL)", bargap=0.24,
                              showlegend=False, title=dict(text="Monthly product revenue", x=0.02, y=0.98))
            month_axis(fig, month_c, nticks=8)
            st.plotly_chart(chart_layout(fig, 410), use_container_width=True)
    if delivered_c and order_c and not sales.empty:
        delivered_total = numeric(sales, delivered_c).sum()
        orders_total = numeric(sales, order_c).sum()
        pending = max(orders_total-delivered_total, 0)
        with right:
            fig = go.Figure(go.Pie(labels=["Delivered","Other order statuses"], values=[delivered_total,pending],
                                   hole=.72, marker=dict(colors=[CYAN,"#34445B"]),
                                   textinfo="percent", hovertemplate="%{label}: %{value:,.0f}<extra></extra>"))
            delivered_pct = (delivered_total / orders_total * 100) if orders_total else 0
            fig.update_layout(title="Order fulfilment mix", showlegend=True, legend=dict(orientation="h",y=-.18),
                              annotations=[dict(text=f"{delivered_pct:.1f}%<br><span style='font-size:11px'>Delivered</span>", x=.5, y=.5, showarrow=False, font=dict(size=23,color=TEXT))])
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
            st.caption(f"{delivered_pct:.1f}% of orders in the selected period are delivered.")
    st.subheader("Monthly performance snapshot")
    show_df(sales, 300)
    st.caption("Revenue = item price value. Customer payments include payment amounts. These are intentionally reported as separate measures.")

elif selection == "Sales Performance":
    page_header("COMMERCIAL PERFORMANCE", "Sales Performance", "Understand monthly order activity, revenue generation and payment patterns.")
    if sales.empty: st.warning("mart_sales_performance not found.")
    else:
        c = list(sales.columns)
        month = find_col(c, ["month_start","order_month","month","period"])
        metrics = [x for x in sales.select_dtypes(include="number").columns]
        preferred = [find_col(c, ["product_revenue"]), find_col(c, ["freight_revenue"]), find_col(c, ["total_customer_payments"]), find_col(c, ["total_orders"])]
        preferred = [x for x in preferred if x in metrics]
        chosen = st.multiselect("Metrics to compare", metrics, default=preferred[:3] or metrics[:2])
        if month and chosen:
            df = date_sorted(sales[[month]+chosen].dropna(subset=[month]), month)
            long = df.melt(id_vars=month, var_name="metric", value_name="value")
            long["value"] = pd.to_numeric(long["value"], errors="coerce")
            long["metric_label"] = long["metric"].map(readable_label)
            fig = px.line(long, x=month, y="value", color="metric_label", markers=True,
                          color_discrete_sequence=[BLUE,CYAN,GOLD,"#B69CFF"])
            fig.update_layout(title=dict(text="Monthly trend comparison", x=0.02),
                              xaxis_title="Month", yaxis_title="Metric value",
                              legend_title_text="Metric", legend=dict(orientation="h", y=-0.28, x=0),
                              margin=dict(l=28,r=24,t=78,b=105))
            month_axis(fig, month, nticks=8)
            st.plotly_chart(chart_layout(fig, 470), use_container_width=True)
        st.markdown("#### Monthly sales detail")
        show_df(sales, 420)

elif selection == "Customer Analytics":
    page_header("CUSTOMER VALUE", "Customer Analytics", "Explore customer segments, their share of the customer base and spending indicators.")
    if customer.empty: st.warning("mart_customer_analytics not found.")
    else:
        c = list(customer.columns)
        seg = find_col(c, ["customer_segment","segment"])
        count = find_col(c, ["total_customers","customers","customer_count"])
        spend = find_col(c, ["total_customer_spending","total_spent","revenue"])
        if seg and count:
            customer[count] = pd.to_numeric(customer[count], errors="coerce").fillna(0)
            total_base = customer[count].sum()
            customer["Customer share"] = customer[count] / total_base * 100 if total_base else 0
            a,b,d = st.columns(3, gap="small")
            with a: st.metric("CUSTOMER SEGMENTS", compact_num(customer[seg].nunique()))
            with b: st.metric("TOTAL CUSTOMERS", compact_num(total_base))
            with d: st.metric("CUSTOMER SPENDING", compact_money(numeric(customer,spend).sum()) if spend else "—")
            fig = px.bar(customer.sort_values(count, ascending=True), x=count, y=seg, orientation="h",
                         text=customer.sort_values(count, ascending=True)[count].map(lambda v: f"{v:,.0f}"),
                         title="Customers by segment", color_discrete_sequence=[BLUE])
            fig.update_traces(textposition="outside", textfont=dict(color=TEXT, size=12), cliponaxis=False,
                              hovertemplate="%{y}<br>Customers: %{x:,.0f}<extra></extra>")
            fig.update_layout(xaxis_title="Customers", yaxis_title="Customer segment", showlegend=False)
            st.plotly_chart(chart_layout(fig, 400), use_container_width=True)
            st.markdown("#### Segment contribution")
            share_cols = st.columns(min(len(customer), 4), gap="small")
            for i, (_, row) in enumerate(customer.sort_values(count, ascending=False).iterrows()):
                with share_cols[i % len(share_cols)]:
                    st.metric(str(row[seg]).upper(), f"{row['Customer share']:.1f}%", help=f"{row[count]:,.0f} customers out of {total_base:,.0f}.")
        else:
            st.warning("Could not identify the customer segment and customer count fields in this mart.")
        st.markdown("#### Customer segment detail")
        show_df(customer, 420)
    st.info("The dbt customer mart segments are shown here. RFM scores from the notebook are a separate analysis and are not presented as persisted warehouse segments.")

elif selection == "Seller Performance":
    page_header("SELLER ECOSYSTEM", "Seller Performance", "Compare seller contribution and understand the project-defined performance groups.")
    if seller.empty: st.warning("mart_seller_performance not found.")
    else:
        c = list(seller.columns)
        sid = find_col(c, ["seller_id"])
        rev = find_col(c, ["product_revenue","seller_revenue","total_revenue","sales"])
        band = find_col(c, ["performance_band","performer_band","seller_performance_segment","seller_performance"])
        a,b,d = st.columns(3, gap="small")
        with a: st.metric("SELLERS IN MART", compact_num(seller[sid].nunique()) if sid else compact_num(len(seller)))
        with b: st.metric("PERFORMANCE GROUPS", compact_num(seller[band].nunique()) if band else "—")
        with d: st.metric("REVENUE MEASURE", "Available" if rev else "Not detected")
        if band and sid:
            dist = seller.groupby(band, dropna=False)[sid].nunique().reset_index(name="seller_count")
            dist[band] = dist[band].astype(str)
            fig = px.bar(dist.sort_values("seller_count", ascending=True), x="seller_count", y=band,
                         orientation="h", text="seller_count", title="Seller distribution by performance group",
                         color_discrete_sequence=[CYAN])
            fig.update_traces(textposition="outside", textfont=dict(color=TEXT), cliponaxis=False)
            fig.update_layout(xaxis_title="Number of sellers", yaxis_title="Performance group", showlegend=False)
            st.plotly_chart(chart_layout(fig, 370), use_container_width=True)
            st.caption("Performance groups are assigned using the project's dbt thresholds based on seller sales: High ≥ R$10,000; Medium ≥ R$3,000 and < R$10,000; Low < R$3,000. These are project-defined analytical bands, not industry benchmarks.")
        if rev and sid:
            top = seller.copy()
            top[rev] = pd.to_numeric(top[rev], errors="coerce")
            top = top.nlargest(15, rev).sort_values(rev).copy()
            top["Seller reference"] = top[sid].map(short_id)
            fig = px.bar(top, x=rev, y="Seller reference", orientation="h", title="Top 15 sellers by revenue",
                         color_discrete_sequence=[BLUE], text=top[rev].map(lambda v: f"R$ {v:,.0f}"))
            fig.update_traces(textposition="outside", textfont=dict(color=TEXT, size=10), cliponaxis=False,
                              hovertemplate="Seller: %{y}<br>Revenue: R$ %{x:,.2f}<extra></extra>")
            fig.update_layout(xaxis_title="Seller revenue (BRL)", yaxis_title="Seller ID (shortened)", showlegend=False)
            st.plotly_chart(chart_layout(fig, 650), use_container_width=True)
        st.markdown("#### Seller detail")
        show_df(seller, 420)
    st.caption("Seller performance bands use the project-defined thresholds documented in the dbt model; they are not external industry benchmarks.")

elif selection == "Delivery Operations":
    page_header("FULFILMENT & LOGISTICS", "Delivery Operations", "Track delivery time and service performance over the observed period.")
    if delivery.empty: st.warning("mart_delivery_analytics not found.")
    else:
        c = list(delivery.columns)
        month = find_col(c, ["month_start","order_month","purchase_month","month","period"])
        nums = delivery.select_dtypes(include="number").columns.tolist()
        chosen = find_col(nums, ["avg_delivery_days","average_actual_delivery_days","average_delivery_days","delivery_days","on_time_delivery_rate","on_time_rate"])
        if chosen:
            st.metric(readable_label(chosen).upper(), f"{numeric(delivery,chosen).mean():,.2f}")
        if month and nums:
            measure = st.selectbox("Delivery measure", nums, index=nums.index(chosen) if chosen in nums else 0,
                                   format_func=readable_label)
            sample_col = find_col(c, ["delivered_orders","total_orders","order_count","orders_count","sample_size"])
            plot_cols = [month, measure] + ([sample_col] if sample_col and sample_col != measure else [])
            df = date_sorted(delivery[plot_cols].dropna(subset=[month, measure]), month)
            df[measure] = pd.to_numeric(df[measure], errors="coerce")
            fig = px.line(df, x=month, y=measure, markers=True, title=readable_label(measure),
                          color_discrete_sequence=[CYAN])
            fig.update_layout(xaxis_title="Month", yaxis_title=readable_label(measure), showlegend=False)
            month_axis(fig, month, nticks=8)
            # Diagnose the first point only when a monthly delivered-order sample count exists.
            if sample_col and sample_col in df.columns and not df.empty:
                first_row = df.iloc[0]
                first_n = pd.to_numeric(pd.Series([first_row[sample_col]]), errors="coerce").iloc[0]
                first_value = first_row[measure]
                if pd.notna(first_n) and first_n < 30:
                    fig.add_annotation(x=first_row[month], y=first_value, text=f"Low sample: {first_n:.0f} orders",
                                       showarrow=True, arrowhead=2, ax=35, ay=-45, font=dict(color=GOLD))
                    st.warning(f"The first displayed month contains only {first_n:,.0f} orders. Treat its delivery-time average as a low-volume observation, not a stable trend.")
                else:
                    st.caption("The chart's first month is shown without a low-sample warning because the mart does not indicate a sample below 30 orders.")
            else:
                st.info("The mart does not expose a monthly order-count field, so the dashboard cannot determine whether the first-month spike is caused by a small sample. It is flagged for investigation, not labeled as a confirmed anomaly.")
            st.plotly_chart(chart_layout(fig, 440), use_container_width=True)
        st.markdown("#### Monthly delivery detail")
        show_df(delivery, 420)
    st.caption("Delivery metrics are based on delivered orders, as defined in the mart.")

elif selection == "Review Intelligence":
    page_header("VOICE OF CUSTOMER", "Review Intelligence", "Monitor customer review scores and score-derived sentiment indicators.")
    if review.empty: st.warning("mart_review_analytics not found.")
    else:
        c = list(review.columns)
        month = find_col(c, ["month_start","review_month","purchase_month","month","period"])
        nums = review.select_dtypes(include="number").columns.tolist()
        score = find_col(nums, ["avg_review_score","average_review_score","review_score"])
        if score: st.metric("AVERAGE REVIEW SCORE", f"{numeric(review,score).mean():,.2f} / 5")
        selected = [x for x in [score, find_col(nums,["positive_rate"]), find_col(nums,["negative_rate"])] if x]
        if month and selected:
            df = date_sorted(review[[month]+selected].dropna(subset=[month]), month)
            long = df.melt(id_vars=month,var_name="indicator",value_name="value")
            long["value"] = pd.to_numeric(long["value"], errors="coerce")
            long["indicator_label"] = long["indicator"].map(readable_label)
            fig = px.line(long,x=month,y="value",color="indicator_label",markers=True,
                          color_discrete_sequence=[BLUE,CYAN,GOLD])
            fig.update_layout(title=dict(text="Review and sentiment trends", x=0.02),
                              xaxis_title="Month", yaxis_title="Score / share",
                              legend_title_text="Indicator", legend=dict(orientation="h",y=-0.28,x=0),
                              margin=dict(l=28,r=24,t=78,b=105))
            month_axis(fig, month, nticks=8)
            st.plotly_chart(chart_layout(fig, 470),use_container_width=True)
        st.markdown("#### Review detail")
        show_df(review, 420)
    st.caption("Sentiment here is derived from review_score categories; it is not NLP analysis of review text.")

else:
    page_header("WAREHOUSE EXPLORER", "Data Explorer", "Inspect the dbt models and warehouse tables available to this dashboard.")
    table = st.selectbox("Select a model or table", TABLES)
    desc = con.execute(f'DESCRIBE SELECT * FROM "{table}"').fetchdf()
    df = load(table)
    row_count = len(df)
    col_count = len(df.columns)
    a,b = st.columns(2, gap="small")
    with a: st.metric("ROWS", f"{row_count:,}")
    with b: st.metric("COLUMNS", f"{col_count:,}")
    st.markdown("#### Schema")
    schema = desc.copy()
    # DuckDB DESCRIBE uses the `null` field for YES/NO nullability; rename for clarity.
    if "null" in schema.columns:
        schema = schema.rename(columns={"null": "is_nullable"})
    schema.columns = [readable_label(c) if c != "is_nullable" else "Is nullable" for c in schema.columns]
    st.dataframe(schema, use_container_width=True, hide_index=True, height=300)
    st.markdown("#### Data preview")
    preview_rows = st.select_slider("Preview rows", options=[100, 250, 500, 1000], value=500)
    st.dataframe(business_table(df.head(preview_rows)), use_container_width=True, hide_index=True, height=520)
    st.caption(f"Showing {min(preview_rows, row_count):,} of {row_count:,} rows across {col_count:,} columns.")

st.markdown("---")
st.markdown('<div style="text-align:right;color:#65758B;font-size:.75rem;">OLIST ANALYTICS  ·  DUCKDB + DBT + STREAMLIT  ·  DA.HEMA</div>', unsafe_allow_html=True)
