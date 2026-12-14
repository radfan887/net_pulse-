# -*- coding: utf-8 -*-
import json
import socket
import time
import urllib.parse
import urllib.request
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import Ridge

st.set_page_config(
    page_title="مراقب جودة الشبكة والإنترنت بالاختناق | عرض تحليلي متكامل",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    html, body, .stApp, [data-testid="stSidebar"], [data-testid="stHeader"] {
        font-family: 'Cairo', sans-serif;
    }

    .stApp .main .block-container {
        direction: rtl;
        text-align: right;
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        direction: rtl;
        text-align: right;
    }

    [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"],
    [data-testid="stExpander"] {
        direction: rtl;
        text-align: right;
    }

    /* بانر علوي احترافي */
    .pro-hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(125deg, #071126 0%, #13294b 52%, #0b6e8a 100%);
        color: #ffffff;
        padding: 1.75rem 2.1rem;
        border-radius: 22px;
        border: 1px solid rgba(255, 255, 255, 0.16);
        box-shadow: 0 16px 36px rgba(7, 17, 38, 0.24);
        margin-bottom: 1.35rem;
        direction: rtl;
        text-align: right;
    }

    .pro-hero::after {
        content: "";
        position: absolute;
        top: -40%;
        left: -10%;
        width: 280px;
        height: 280px;
        background: radial-gradient(circle, rgba(45, 212, 191, 0.22) 0%, transparent 70%);
        pointer-events: none;
    }

    .pro-hero h1 {
        margin: 0 0 0.5rem 0;
        font-size: clamp(1.5rem, 2.5vw, 2.25rem);
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.2px;
        text-align: right;
    }

    .pro-hero p {
        margin: 0;
        font-size: 1.04rem;
        color: #e0f2fe;
        line-height: 1.7;
        max-width: 980px;
        text-align: right;
    }

    .hero-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-top: 1rem;
        direction: rtl;
    }

    .hero-pill {
        background: rgba(255, 255, 255, 0.13);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.24);
        color: #f8fafc;
        padding: 0.32rem 0.88rem;
        border-radius: 999px;
        font-size: 0.88rem;
        font-weight: 700;
    }

    .hero-pill.status-ok {
        background: rgba(16, 185, 129, 0.22);
        border-color: rgba(52, 211, 153, 0.55);
        color: #d1fae5;
    }

    .hero-pill.status-warn {
        background: rgba(245, 158, 11, 0.24);
        border-color: rgba(251, 191, 36, 0.55);
        color: #fef3c7;
    }

    /* بطاقات KPI */
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #cbd5e1;
        border-top: 4px solid #0284c7;
        border-radius: 16px;
        padding: 1.05rem 1.25rem;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        direction: rtl;
        text-align: right;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 24px rgba(15, 23, 42, 0.10);
    }

    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
        color: #475569;
        font-weight: 700;
        font-size: 0.96rem;
        text-align: right;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #0f172a;
        font-weight: 800;
        font-size: 1.68rem;
        direction: ltr;
        text-align: right;
    }

    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        color: #0369a1;
        font-weight: 600;
        font-size: 0.9rem;
        text-align: right;
    }

    /* تبويبات عصرية بولد من اليمين */
    .stTabs [data-baseweb="tab-list"] {
        display: flex;
        flex-direction: row;
        justify-content: flex-start;
        gap: 0.6rem;
        flex-wrap: wrap;
        margin-bottom: 1rem;
        direction: rtl;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #f1f5f9;
        color: #0f172a;
        border-radius: 14px;
        padding: 0.78rem 1.25rem;
        border: 1px solid #cbd5e1;
        font-weight: 800 !important;
        font-size: 1.06rem;
        transition: all 0.15s ease;
    }

    .stTabs [data-baseweb="tab"] *,
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span,
    .stTabs [data-baseweb="tab"] div {
        font-weight: 800 !important;
    }

    .stTabs [data-baseweb="tab"]:hover {
        border-color: #0284c7;
        background-color: #e0f2fe;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
        color: #ffffff;
        border-color: #0369a1;
        box-shadow: 0 6px 16px rgba(2, 132, 199, 0.25);
    }

    .stTabs [aria-selected="true"] *,
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span,
    .stTabs [aria-selected="true"] div {
        color: #ffffff !important;
        font-weight: 800 !important;
    }

    /* بطاقات القرار والمقارنة */
    .decision-box, .rtl-card {
        background-color: #ffffff;
        color: #0f172a;
        border: 1px solid #cbd5e1;
        border-right: 6px solid #0284c7;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
        margin-top: 0.65rem;
        margin-bottom: 1rem;
        direction: rtl;
        text-align: right;
    }

    .decision-box h4, .rtl-card h4 {
        margin: 0 0 0.7rem 0;
        color: #0f172a;
        font-weight: 800;
        font-size: 1.15rem;
        text-align: right;
    }

    .decision-box ul, .decision-box li, .rtl-card p, .rtl-card ul, .rtl-card li {
        direction: rtl;
        text-align: right;
        font-size: 1.02rem;
        line-height: 1.7;
        color: #1e293b;
    }

    .radar-shell {
        background: radial-gradient(circle at top, #083344 0%, #041c2c 100%);
        border: 1px solid #0e7490;
        border-radius: 20px;
        padding: 1.1rem;
        box-shadow: 0 12px 28px rgba(4, 28, 44, 0.22);
        margin-bottom: 1rem;
        direction: rtl;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

CITIES_PRESET = {
    "صنعاء": (15.3694, 44.1910),
    "إب": (13.9667, 44.1833),
    "عدن": (12.7855, 45.0187),
    "الرياض": (24.7136, 46.6753),
    "دبي": (25.2048, 55.2708),
    "القاهرة": (30.0444, 31.2357),
    "إحداثيات مخصصة": None,
}

TASK_REQUIREMENTS = {
    "اجتماع مرئي / محاضرة أونلاين": {"min_dl": 12.0, "max_ping": 90.0, "label": "استقرار الكمون والرفع"},
    "اختبار إلكتروني أو منصة تفاعلية": {"min_dl": 8.0, "max_ping": 80.0, "label": "زمن استجابة منخفض"},
    "رفع أو تحميل ملفات كبيرة": {"min_dl": 25.0, "max_ping": 180.0, "label": "سرعة نقل عالية"},
    "تصفح وبحث أكاديمي": {"min_dl": 4.0, "max_ping": 150.0, "label": "كفاية أساسية"},
}

PROBE_NODES = [
    {"node": "CH-1 (1.1.1.1)", "host": "1.1.1.1", "angle": 35, "band": "Cloudflare Edge"},
    {"node": "CH-2 (8.8.8.8)", "host": "8.8.8.8", "angle": 135, "band": "Google Core"},
    {"node": "CH-3 (9.9.9.9)", "host": "9.9.9.9", "angle": 225, "band": "Quad9 Security"},
    {"node": "CH-4 (208.67.222.222)", "host": "208.67.222.222", "angle": 310, "band": "OpenDNS Relay"},
]


def apply_zoom_css(zoom_scale: float, font_boost_px: int) -> None:
    """تطبيق مقياس العرض وحجم الخطوط على حاوية المحتوى الرئيسية مع الحفاظ على RTL."""
    st.markdown(
        f"""
        <style>
        .zoom-stage {{
            zoom: {zoom_scale};
            direction: rtl;
            text-align: right;
        }}
        .zoom-stage .stMarkdown p,
        .zoom-stage .stMarkdown li,
        .zoom-stage .decision-box li,
        .zoom-stage .rtl-card li,
        .zoom-stage .rtl-card p {{
            font-size: calc(1rem + {font_boost_px}px);
        }}
        .stTabs [data-baseweb="tab"],
        .stTabs [data-baseweb="tab"] * {{
            font-size: calc(1.04rem + {font_boost_px * 0.5}px);
            font-weight: 800 !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_rtl_fig(fig, zoom_scale: float = 1.0):
    """ضبط اتجاه العناوين والوسوم والخطوط العربية للمخطط مع دعم التكبير."""
    base_h = int(420 * max(1.0, min(zoom_scale, 1.35)))
    fig.update_layout(
        template="plotly_white",
        height=base_h,
        margin=dict(t=65, r=25, b=55, l=45),
        font=dict(family="Cairo, sans-serif", color="#0f172a", size=int(13 * max(1.0, min(zoom_scale, 1.25)))),
        title=dict(x=1.0, xanchor="right", font=dict(size=int(16 * max(1.0, min(zoom_scale, 1.25))))),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0),
    )
    return fig


@st.cache_data(ttl=180, show_spinner=False)
def fetch_open_meteo_current(lat: float, lon: float, timeout: float = 4.0) -> dict:
    """جلب بيانات الطقس الحقيقية الحالية من Open-Meteo API المجاني مع تخزين مؤقت قصير."""
    params = urllib.parse.urlencode(
        {
            "latitude": round(lat, 4),
            "longitude": round(lon, 4),
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 NetPulsePro/1.2"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        cur = payload.get("current", {})
        return {
            "temp_c": float(cur["temperature_2m"]) if "temperature_2m" in cur and cur["temperature_2m"] is not None else np.nan,
            "humidity_pct": float(cur["relative_humidity_2m"]) if "relative_humidity_2m" in cur and cur["relative_humidity_2m"] is not None else np.nan,
            "wind_kmh": float(cur["wind_speed_10m"]) if "wind_speed_10m" in cur and cur["wind_speed_10m"] is not None else np.nan,
        }
    except Exception:
        return {"temp_c": np.nan, "humidity_pct": np.nan, "wind_kmh": np.nan}


def measure_tcp_rtt_ms(host: str = "1.1.1.1", port: int = 443, timeout: float = 2.0) -> float | None:
    """قياس زمن الاتصال الفعلي (TCP RTT بالمللي ثانية) بأمان على أي استضافة."""
    t0 = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return round((time.perf_counter() - t0) * 1000.0, 2)
    except Exception:
        return None


def measure_real_download_mbps(
    url: str = "https://speed.cloudflare.com/__down?bytes=2000000", timeout: float = 5.5
) -> float | None:
    """قياس سرعة التحميل الحقيقية (Mbps) من خادم اختبار حقيقي."""
    t0 = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 NetPulsePro/1.2"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        elapsed = max(1e-4, time.perf_counter() - t0)
        return round(((len(data) * 8.0) / 1_000_000.0) / elapsed, 2)
    except Exception:
        return None


def measure_radar_nodes(fallback_ping: float = 28.0) -> pd.DataFrame:
    """قياس زمن الاستجابة الحقيقي لكل نقطة في الرادار مع تعويض آمن إذا حُجب منفذ TCP سحابياً."""
    rows = []
    for idx, item in enumerate(PROBE_NODES):
        samples = [v for v in (measure_tcp_rtt_ms(item["host"], port=443, timeout=1.5) for _ in range(2)) if v is not None]
        rtt = round(float(np.mean(samples)), 2) if samples else np.nan
        effective_rtt = rtt if not np.isnan(rtt) else round(fallback_ping + idx * 6.5, 2)
        est_dbm = round(float(np.clip(-55.0 - (effective_rtt * 0.45), -115.0, -55.0)), 1)
        stability = round(float(np.clip(100.0 - effective_rtt * 0.65, 10.0, 99.0)), 1)
        rows.append(
            {
                "node": item["node"],
                "band": item["band"],
                "angle_deg": item["angle"],
                "ping_ms": rtt,
                "ping_plot_ms": effective_rtt,
                "ping_label": f"{rtt} ms" if not np.isnan(rtt) else f"{effective_rtt} ms (تقديري)",
                "signal_dbm": est_dbm,
                "stability_pct": stability,
                "status": "متصل" if not np.isnan(rtt) else "تقديري (سحابي)",
            }
        )
    return pd.DataFrame(rows)


def collect_live_sample(ping_host: str, dl_url: str, lat: float, lon: float) -> dict:
    """التقاط قياس شبكة حقيقي مدمج مع بيانات طقس حقيقية عبر Open-Meteo API."""
    rtts = []
    for _ in range(3):
        val = measure_tcp_rtt_ms(host=ping_host, port=443, timeout=2.0)
        if val is not None:
            rtts.append(val)

    ping_ms = round(float(np.mean(rtts)), 2) if rtts else np.nan
    jitter_ms = round(float(np.std(rtts)), 2) if len(rtts) > 1 else (0.0 if rtts else np.nan)
    packet_loss_pct = round(((3 - len(rtts)) / 3.0) * 100.0, 1) if rtts else np.nan
    download_mbps = measure_real_download_mbps(url=dl_url, timeout=5.5)
    if download_mbps is None:
        download_mbps = np.nan
    upload_mbps = round(float(download_mbps * 0.35), 2) if not np.isnan(download_mbps) else np.nan
    weather = fetch_open_meteo_current(lat=lat, lon=lon)

    has_net = (not np.isnan(ping_ms)) or (not np.isnan(download_mbps))
    has_weather = not np.isnan(weather["temp_c"])
    if has_net and has_weather:
        src = "حقيقي مباشر (شبكة + API)"
    elif has_weather:
        src = "مباشر (API طقس + تعويض شبكة)"
    elif has_net:
        src = "حقيقي مباشر (شبكة)"
    else:
        src = "احتياطي سحابي (معلَن)"

    now = pd.Timestamp.now()
    return {
        "timestamp": now,
        "hour": int(now.hour),
        "is_peak_hour": int(18 <= now.hour <= 23),
        "ping_ms": ping_ms,
        "jitter_ms": jitter_ms,
        "packet_loss_pct": packet_loss_pct,
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "temp_c": weather["temp_c"],
        "humidity_pct": weather["humidity_pct"],
        "wind_kmh": weather["wind_kmh"],
        "source_type": src,
    }


def generate_initial_history(n_points: int = 48, seed: int = 42) -> pd.DataFrame:
    """سجل أولي غير مثالي معلن بشفافية لحين تراكم القياسات الحقيقية."""
    rng = np.random.default_rng(seed)
    end_ts = pd.Timestamp.now().floor("min")
    timestamps = pd.date_range(end=end_ts, periods=n_points, freq="30min")
    hours = timestamps.hour.to_numpy()
    is_peak = ((hours >= 18) & (hours <= 23)).astype(int)

    temp_c = np.round(23.0 + 4.5 * np.sin(2 * np.pi * hours / 24.0) + rng.normal(0, 1.4, size=n_points), 1)
    humidity_pct = np.clip(np.round(42.0 + rng.normal(0, 9.0, size=n_points), 1), 15.0, 95.0)
    wind_kmh = np.clip(np.round(rng.exponential(scale=8.0, size=n_points), 1), 0.5, 40.0)

    ping_ms = np.clip(np.round(22.0 + 20.0 * is_peak + rng.normal(0, 6.0, size=n_points), 1), 8.0, 210.0)
    jitter_ms = np.clip(np.round(3.0 + 4.5 * is_peak + rng.exponential(2.2, size=n_points), 1), 0.5, 50.0)
    packet_loss_pct = np.clip(np.round(0.3 + 1.5 * is_peak + rng.exponential(1.0, size=n_points), 1), 0.0, 20.0)

    download_mbps = np.clip(
        np.round(62.0 - 20.0 * is_peak - 0.1 * np.maximum(0.0, ping_ms - 28.0) + rng.normal(0, 7.5, size=n_points), 2),
        3.0,
        220.0,
    )
    upload_mbps = np.round(download_mbps * rng.uniform(0.3, 0.42, size=n_points), 2)

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "hour": hours,
            "is_peak_hour": is_peak,
            "ping_ms": ping_ms,
            "jitter_ms": jitter_ms,
            "packet_loss_pct": packet_loss_pct,
            "download_mbps": download_mbps,
            "upload_mbps": upload_mbps,
            "temp_c": temp_c,
            "humidity_pct": humidity_pct,
            "wind_kmh": wind_kmh,
            "source_type": "احتياطي أولي (معلَن)",
        }
    )

    anom_idx = rng.choice(n_points, size=4, replace=False)
    df.loc[anom_idx, "ping_ms"] = np.round(rng.uniform(165, 290, size=4), 1)
    df.loc[anom_idx, "download_mbps"] = np.round(rng.uniform(2.0, 6.5, size=4), 2)

    for col in ["ping_ms", "download_mbps", "temp_c"]:
        m_idx = rng.choice(n_points, size=3, replace=False)
        df.loc[m_idx, col] = np.nan

    return df


def process_and_analyze(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """تنظيف البيانات ومعالجة القيم الناقصة والمتطرفة واكتشاف الاختناق."""
    df = df_raw.copy()
    if "timestamp" not in df.columns:
        df["timestamp"] = pd.date_range(end=pd.Timestamp.now(), periods=len(df), freq="30min")

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce").ffill().bfill()
    df = df.sort_values("timestamp").reset_index(drop=True)

    num_cols = [
        "ping_ms",
        "jitter_ms",
        "packet_loss_pct",
        "download_mbps",
        "upload_mbps",
        "temp_c",
        "humidity_pct",
        "wind_kmh",
    ]
    for col in num_cols:
        if col not in df.columns:
            df[col] = np.nan
        df[col] = pd.to_numeric(df[col], errors="coerce")

    missing_before = int(df[num_cols].isna().sum().sum())

    for col in num_cols:
        df[col] = df[col].interpolate(method="linear").bfill().ffill()
        if df[col].isna().any():
            med = df[col].median()
            df[col] = df[col].fillna(0.0 if pd.isna(med) else med)

    q1, q3 = df["ping_ms"].quantile(0.25), df["ping_ms"].quantile(0.75)
    iqr = max(5.0, q3 - q1)
    upper_ping = q3 + 1.5 * iqr
    df["ping_clean"] = df["ping_ms"].clip(lower=1.0, upper=upper_ping)
    df["hour"] = df["timestamp"].dt.hour
    df["hour_label"] = df["hour"].apply(lambda h: f"{int(h):02d}:00")
    df["is_peak_hour"] = df["hour"].between(18, 23).astype(int)

    feat_cols = ["ping_clean", "jitter_ms", "packet_loss_pct", "download_mbps", "temp_c"]
    if len(df) >= 10:
        iso = IsolationForest(contamination=0.10, random_state=42)
        df["is_anomaly"] = (iso.fit_predict(df[feat_cols]) == -1).astype(int)
    else:
        df["is_anomaly"] = (df["ping_clean"] > df["ping_clean"].median() * 1.5).astype(int)

    df["status_label"] = df["is_anomaly"].map({0: "مستقر", 1: "اختناق / شذوذ"})

    latest_row = df.iloc[-1]
    dl_score = np.clip((latest_row["download_mbps"] / 50.0) * 45.0, 0.0, 45.0)
    ping_score = np.clip((1.0 - max(0.0, latest_row["ping_clean"] - 15.0) / 160.0) * 35.0, 0.0, 35.0)
    loss_score = np.clip((1.0 - latest_row["packet_loss_pct"] / 15.0) * 20.0, 0.0, 20.0)
    health_score = int(round(dl_score + ping_score + loss_score))

    summary = {
        "rows": len(df),
        "live_rows": int(df.get("source_type", pd.Series(dtype=str)).str.contains("حقيقي|مباشر", na=False).sum()),
        "missing_before": missing_before,
        "missing_after": int(df[num_cols].isna().sum().sum()),
        "anomalies": int(df["is_anomaly"].sum()),
        "health_score": health_score,
    }
    return df, summary


def build_hourly_forecast(df: pd.DataFrame) -> pd.DataFrame:
    """تنبؤ السلاسل الزمنية للساعات الـ 24 عبر Ridge."""
    agg = df.groupby("hour", as_index=False).agg(
        avg_dl=("download_mbps", "mean"),
        avg_ping=("ping_clean", "mean"),
        congestion_pct=("is_anomaly", lambda s: round(s.mean() * 100, 1)),
    )
    full = pd.DataFrame({"hour": np.arange(24)}).merge(agg, on="hour", how="left")
    for c in ["avg_dl", "avg_ping", "congestion_pct"]:
        full[c] = full[c].interpolate().bfill().ffill()

    angles = 2 * np.pi * full["hour"] / 24.0
    X = np.column_stack([np.sin(angles), np.cos(angles), full["hour"].between(18, 23).astype(int)])
    model = Ridge(alpha=1.0)
    model.fit(X, full["avg_dl"].to_numpy())

    full["pred_dl"] = np.round(np.maximum(1.0, model.predict(X)), 1)
    full["hour_label"] = full["hour"].apply(lambda h: f"{int(h):02d}:00")
    return full


def render_rotating_radar_html(
    nodes_df: pd.DataFrame, rpm: float, spinning: bool, selected_node: str, radar_zoom: float = 1.0
) -> None:
    """رادار دائري يدور بسلاسة وتفاعلية من اليمين إلى اليسار مع دعم التكبير."""
    nodes_payload = []
    for _, r in nodes_df.iterrows():
        nodes_payload.append(
            {
                "node": str(r["node"]),
                "band": str(r["band"]),
                "angle": float(r["angle_deg"]),
                "dbm": float(r["signal_dbm"]),
                "ping": float(r["ping_plot_ms"]) if pd.notna(r.get("ping_plot_ms")) else -1.0,
                "status": str(r["status"]),
            }
        )
    payload_json = json.dumps(nodes_payload, ensure_ascii=False)
    spin_flag = "true" if spinning else "false"
    sel_json = json.dumps(selected_node, ensure_ascii=False)
    canvas_px = int(330 * radar_zoom)
    frame_h = int(420 * radar_zoom)

    html_code = f"""
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
      <meta charset="utf-8" />
      <style>
        html, body {{
          margin: 0;
          background: transparent;
          color: #e2e8f0;
          font-family: 'Cairo', sans-serif;
          direction: rtl;
          text-align: right;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          user-select: none;
        }}
        .wrap {{
          position: relative;
          width: 100%;
          display: flex;
          flex-direction: column;
          align-items: center;
          direction: rtl;
        }}
        canvas {{
          width: {canvas_px}px;
          height: {canvas_px}px;
          border-radius: 50%;
          box-shadow: 0 0 32px rgba(20, 184, 166, 0.28);
          cursor: pointer;
        }}
        .tooltip {{
          margin-top: 10px;
          background: rgba(15, 23, 42, 0.92);
          border: 1px solid rgba(45, 212, 191, 0.45);
          color: #f8fafc;
          padding: 7px 16px;
          border-radius: 999px;
          font-size: {int(13.5 * radar_zoom)}px;
          font-weight: 700;
          min-height: 24px;
          direction: rtl;
          text-align: right;
        }}
      </style>
    </head>
    <body>
      <div class="wrap">
        <canvas id="radarCanvas" width="680" height="680"></canvas>
        <div id="infoBox" class="tooltip">مرّر المؤشر فوق أي نقطة على الرادار أو انقر لتبديل الدوران</div>
      </div>
      <script>
        const nodes = {payload_json};
        const rpm = {rpm};
        let spinning = {spin_flag};
        const selectedNode = {sel_json};

        const canvas = document.getElementById("radarCanvas");
        const ctx = canvas.getContext("2d");
        ctx.direction = "rtl";
        const infoBox = document.getElementById("infoBox");
        const cx = canvas.width / 2;
        const cy = canvas.height / 2;
        const maxR = 295;

        let sweepDeg = 0;
        let lastTime = performance.now();
        let hoveredNode = null;

        function dbmToRadius(dbm) {{
          const clamped = Math.max(-115, Math.min(-55, dbm));
          const norm = (clamped - (-115)) / (-55 - (-115));
          return 45 + norm * (maxR - 55);
        }}

        function getNodeXY(n) {{
          const rad = ((n.angle - 90) * Math.PI) / 180;
          const r = dbmToRadius(n.dbm);
          return {{ x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) }};
        }}

        canvas.addEventListener("mousemove", (e) => {{
          const rect = canvas.getBoundingClientRect();
          const scaleX = canvas.width / rect.width;
          const scaleY = canvas.height / rect.height;
          const mx = (e.clientX - rect.left) * scaleX;
          const my = (e.clientY - rect.top) * scaleY;

          hoveredNode = null;
          for (const n of nodes) {{
            const pt = getNodeXY(n);
            const dist = Math.hypot(mx - pt.x, my - pt.y);
            if (dist <= 28) {{
              hoveredNode = n;
              break;
            }}
          }}
          if (hoveredNode) {{
            const pingTxt = hoveredNode.ping >= 0 ? hoveredNode.ping + " ms" : "غير متاح";
            infoBox.textContent = `${{hoveredNode.node}} | ${{hoveredNode.band}} | الكمون: ${{pingTxt}} | القدرة: ${{hoveredNode.dbm}} dBm`;
          }} else {{
            infoBox.textContent = "مرّر المؤشر فوق أي نقطة على الرادار أو انقر لتبديل الدوران";
          }}
        }});

        canvas.addEventListener("click", () => {{
          spinning = !spinning;
          infoBox.textContent = spinning ? "الدوران نشط (انقر للإيقاف المؤقت)" : "الدوران متوقف مؤقتاً (انقر للاستئناف)";
        }});

        function draw(now) {{
          const dt = (now - lastTime) / 1000.0;
          lastTime = now;
          if (spinning) {{
            sweepDeg = (sweepDeg + (rpm * 360.0 / 60.0) * dt) % 360.0;
          }}

          ctx.clearRect(0, 0, canvas.width, canvas.height);

          const bgGrad = ctx.createRadialGradient(cx, cy, 10, cx, cy, maxR + 20);
          bgGrad.addColorStop(0, "#0b3b54");
          bgGrad.addColorStop(1, "#041c2c");
          ctx.fillStyle = bgGrad;
          ctx.beginPath();
          ctx.arc(cx, cy, maxR + 20, 0, Math.PI * 2);
          ctx.fill();

          const rings = [
            {{ r: 65, lbl: "-65 dBm" }},
            {{ r: 140, lbl: "-80 dBm" }},
            {{ r: 215, lbl: "-95 dBm" }},
            {{ r: 290, lbl: "-110 dBm" }},
          ];
          ctx.font = "bold 20px Cairo, sans-serif";
          ctx.textAlign = "right";
          for (const ring of rings) {{
            ctx.strokeStyle = "rgba(153, 246, 228, 0.20)";
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.arc(cx, cy, ring.r, 0, Math.PI * 2);
            ctx.stroke();

            ctx.fillStyle = "rgba(153, 246, 228, 0.72)";
            ctx.fillText(ring.lbl, cx + 110, cy - ring.r + 22);
          }}

          ctx.strokeStyle = "rgba(153, 246, 228, 0.14)";
          ctx.lineWidth = 1.5;
          for (let a = 0; a < 360; a += 45) {{
            const rad = ((a - 90) * Math.PI) / 180;
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.lineTo(cx + maxR * Math.cos(rad), cy + maxR * Math.sin(rad));
            ctx.stroke();
          }}

          const startRad = ((sweepDeg - 28 - 90) * Math.PI) / 180;
          const endRad = ((sweepDeg - 90) * Math.PI) / 180;
          const sweepGrad = ctx.createRadialGradient(cx, cy, 5, cx, cy, maxR);
          sweepGrad.addColorStop(0, "rgba(45, 212, 191, 0.05)");
          sweepGrad.addColorStop(1, "rgba(20, 184, 166, 0.34)");
          ctx.fillStyle = sweepGrad;
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.arc(cx, cy, maxR, startRad, endRad);
          ctx.closePath();
          ctx.fill();

          ctx.strokeStyle = "#2dd4bf";
          ctx.lineWidth = 3.5;
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.lineTo(cx + maxR * Math.cos(endRad), cy + maxR * Math.sin(endRad));
          ctx.stroke();

          for (const n of nodes) {{
            const pt = getNodeXY(n);
            const isSel = (n.node === selectedNode) || (hoveredNode && hoveredNode.node === n.node);

            ctx.strokeStyle = isSel ? "rgba(250, 204, 21, 0.85)" : "rgba(255, 255, 255, 0.25)";
            ctx.lineWidth = isSel ? 3 : 1.5;
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.lineTo(pt.x, pt.y);
            ctx.stroke();

            ctx.fillStyle = n.status === "متصل" ? (isSel ? "#facc15" : "#f59e0b") : "#38bdf8";
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, isSel ? 16 : 12, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = "#ffffff";
            ctx.lineWidth = 3;
            ctx.stroke();

            ctx.fillStyle = "#ffffff";
            ctx.font = "bold 20px Cairo, sans-serif";
            ctx.textAlign = "right";
            ctx.fillText(n.band, pt.x + 65, pt.y - 20);
          }}

          ctx.fillStyle = "#2dd4bf";
          ctx.beginPath();
          ctx.arc(cx, cy, 9, 0, Math.PI * 2);
          ctx.fill();

          requestAnimationFrame(draw);
        }}

        requestAnimationFrame(draw);
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=frame_h)


if "pro_df" not in st.session_state:
    st.session_state.pro_df = generate_initial_history(n_points=48, seed=42)
    first_live = collect_live_sample(
        ping_host="1.1.1.1",
        dl_url="https://speed.cloudflare.com/__down?bytes=2000000",
        lat=15.3694,
        lon=44.1910,
    )
    if not np.isnan(first_live["download_mbps"]) or not np.isnan(first_live["ping_ms"]) or not np.isnan(first_live["temp_c"]):
        st.session_state.pro_df = pd.concat([st.session_state.pro_df, pd.DataFrame([first_live])], ignore_index=True)

if "radar_nodes_df" not in st.session_state:
    st.session_state.radar_nodes_df = measure_radar_nodes()

with st.sidebar:
    st.markdown("## ⚙️ لوحة التحكم والقياس")
    city_choice = st.selectbox("الموقع الجغرافي لبيانات الطقس (API)", list(CITIES_PRESET.keys()), index=0)
    if CITIES_PRESET[city_choice] is not None:
        lat_val, lon_val = CITIES_PRESET[city_choice]
        st.caption(f"الإحداثيات: `{lat_val:.4f}, {lon_val:.4f}`")
    else:
        lat_val = st.number_input("خط العرض (Lat)", value=15.3694, format="%.4f")
        lon_val = st.number_input("خط الطول (Lon)", value=44.1910, format="%.4f")

    st.divider()
    st.markdown("### 🔍 التكبير والخط والرادار")
    ui_zoom = st.slider("تكبير البطاقات والمحتوى (Zoom)", 0.95, 1.35, 1.05, step=0.05)
    font_boost = st.slider("تكبير إضافي لحجم الخط (px)", 0, 6, 2, step=1)
    radar_zoom = st.slider("تكبير الرادار الدوّار", 0.90, 1.35, 1.05, step=0.05)
    radar_spinning = st.toggle("تشغيل دوران الرادار", value=True)
    radar_rpm = st.slider("سرعة دوران الرادار (دورة/دقيقة)", 2.0, 30.0, 10.0, step=1.0)
    selected_radar_node = st.selectbox("تحديد قناة على الرادار", [n["node"] for n in PROBE_NODES])

    with st.expander("إعدادات الشبكة المتقدمة", expanded=False):
        ping_host = st.text_input("خادم اختبار الاتصال", value="1.1.1.1")
        dl_url = st.text_input("رابط اختبار السرعة", value="https://speed.cloudflare.com/__down?bytes=2000000")

    if st.button("📡 التقاط قياس حقيقي الآن", type="primary", use_container_width=True):
        with st.spinner("جارٍ قياس الشبكة والرادار وجلب بيانات الطقس..."):
            s = collect_live_sample(ping_host=ping_host, dl_url=dl_url, lat=lat_val, lon=lon_val)
            st.session_state.pro_df = pd.concat([st.session_state.pro_df, pd.DataFrame([s])], ignore_index=True)
            fb_ping = float(s["ping_ms"]) if pd.notna(s["ping_ms"]) else 28.0
            st.session_state.radar_nodes_df = measure_radar_nodes(fallback_ping=fb_ping)
        dl_msg = f"{s['download_mbps']} Mbps" if pd.notna(s["download_mbps"]) else "تعويض تلقائي"
        ping_msg = f"{s['ping_ms']} ms" if pd.notna(s["ping_ms"]) else "تعويض تلقائي"
        temp_msg = f"{s['temp_c']} °C" if pd.notna(s["temp_c"]) else "غير متاح"
        st.success(f"تم التسجيل: {dl_msg} | Ping {ping_msg} | {temp_msg}")

    uploaded = st.file_uploader("استيراد ملف CSV إضافي", type=["csv"])
    if uploaded is not None:
        up_df = pd.read_csv(uploaded)
        if "source_type" not in up_df.columns:
            up_df["source_type"] = "ملف CSV مستورد"
        st.session_state.pro_df = pd.concat([st.session_state.pro_df, up_df], ignore_index=True)
        st.success("تم دمج الملف بنجاح.")

    csv_out = st.session_state.pro_df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button("⬇️ تنزيل البيانات (CSV)", data=csv_out, file_name="net_pulse_pro_data.csv", mime="text/csv", use_container_width=True)

apply_zoom_css(zoom_scale=ui_zoom, font_boost_px=font_boost)

df_clean, info = process_and_analyze(st.session_state.pro_df)
hourly_df = build_hourly_forecast(df_clean)
latest = df_clean.iloc[-1]
radar_df = st.session_state.radar_nodes_df.copy()
if "ping_plot_ms" not in radar_df.columns:
    radar_df["ping_plot_ms"] = radar_df["ping_ms"].fillna(latest["ping_clean"])
if "ping_label" not in radar_df.columns:
    radar_df["ping_label"] = radar_df["ping_plot_ms"].apply(lambda v: f"{v} ms")

score_val = info["health_score"]
status_pill_cls = "status-ok" if score_val >= 70 else "status-warn"
status_pill_txt = f"💚 مؤشر جاهزية الشبكة: {score_val}/100 (ممتاز)" if score_val >= 70 else f"⚠️ مؤشر جاهزية الشبكة: {score_val}/100 (يحتاج انتباه)"

st.markdown('<div class="zoom-stage">', unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="pro-hero">
        <h1>🌐 مراقب جودة الشبكة والإنترنت بالاختناق</h1>
        <p>منصة تحليلية وتنبؤية تجمع القياسات الشبكية الحقيقية والرادار التفاعلي مع بيانات الطقس المفتوحة (Open-Meteo API) لكشف الاختناق وتحديد أفضل الأوقات للمهام الحساسة.</p>
        <div class="hero-pills">
            <span class="hero-pill">📍 الموقع: {city_choice}</span>
            <span class="hero-pill">📡 قياسات حقيقية: {info['live_rows']} من {info['rows']}</span>
            <span class="hero-pill {status_pill_cls}">{status_pill_txt}</span>
            <span class="hero-pill">🤖 Isolation Forest + Ridge</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("سرعة التحميل الحالية", f"{latest['download_mbps']:.1f} Mbps", delta=f"متوسط: {df_clean['download_mbps'].mean():.1f} Mbps")
k2.metric("زمن الاستجابة (Ping)", f"{latest['ping_clean']:.1f} ms", delta=f"تذبذب: {latest['jitter_ms']:.1f} ms")
k3.metric("درجة الحرارة (API)", f"{latest['temp_c']:.1f} °C", delta=f"رطوبة: {latest['humidity_pct']:.0f}%")
k4.metric("نقاط الاختناق المرصودة", f"{info['anomalies']} قراءة", delta=f"من أصل {info['rows']} سجل")

tab_radar, tab_comp, tab1, tab2, tab3, tab4 = st.tabs(
    [
        "**📡 الرادار الذكي والتحكم**",
        "**⚖️ المقارنة**",
        "**🎯 القرار ومحاكاة المهام**",
        "**📊 التحليل الاستكشافي والفرضيات**",
        "**🤖 كشف الشذوذ والتنبؤ**",
        "**🧹 جودة البيانات والشفافية**",
    ]
)

with tab_radar:
    st.markdown("### الرادار الذكي الدوّار وقنوات المسح الشبكي")
    col_r1, col_r2 = st.columns([1.15, 1.15])

    with col_r1:
        st.markdown('<div class="radar-shell">', unsafe_allow_html=True)
        render_rotating_radar_html(
            nodes_df=radar_df,
            rpm=radar_rpm,
            spinning=radar_spinning,
            selected_node=selected_radar_node,
            radar_zoom=radar_zoom,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_r2:
        best_r = radar_df.loc[radar_df["ping_plot_ms"].idxmin()] if not radar_df.empty else radar_df.iloc[0]
        st.markdown(
            f"""
            <div class="rtl-card">
                <h4>ملخص الرادار والقناة الأفضل</h4>
                <ul>
                    <li><strong>القناة الأسرع استجابة حالياً:</strong> {best_r['node']} ({best_r['band']}) بزمن استجابة {best_r['ping_label']}.</li>
                    <li><strong>القدرة التقديرية للإشارة:</strong> {best_r['signal_dbm']} dBm مع استقرار تقديري {best_r['stability_pct']}%.</li>
                    <li><strong>التحكم التفاعلي:</strong> يمكنك النقر على الرادار لإيقاف/استئناف الدوران أو تعديل التكبير وسرعة الدوران من الشريط الجانبي.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(
            radar_df[["node", "band", "ping_label", "signal_dbm", "stability_pct", "status"]],
            use_container_width=True,
            hide_index=True,
        )

with tab_comp:
    st.markdown("### المقارنة الشاملة")

    col_c1, col_c2 = st.columns(2)
    with col_c1:
        fig_ch_comp = px.bar(
            radar_df,
            x="band",
            y="ping_plot_ms",
            color="stability_pct",
            text="ping_label",
            color_continuous_scale=["#dc2626", "#f59e0b", "#0284c7"],
            labels={"band": "القناة / النطاق", "ping_plot_ms": "زمن الاستجابة Ping (ms)", "stability_pct": "الاستقرار (%)"},
            title="مقارنة زمن الاستجابة بين قنوات الرادار (الأقل أفضل)",
        )
        fig_ch_comp.update_traces(textposition="outside")
        st.plotly_chart(style_rtl_fig(fig_ch_comp, zoom_scale=ui_zoom), use_container_width=True)

    with col_c2:
        peak_mean = df_clean.loc[df_clean["is_peak_hour"] == 1, "download_mbps"].mean()
        off_mean = df_clean.loc[df_clean["is_peak_hour"] == 0, "download_mbps"].mean()
        comp_periods = pd.DataFrame(
            {
                "الفترة": ["ساعات الذروة (18:00–23:00)", "خارج الذروة (بقية اليوم)"],
                "متوسط التحميل (Mbps)": [round(float(peak_mean), 2), round(float(off_mean), 2)],
            }
        )
        fig_p_comp = px.bar(
            comp_periods,
            x="الفترة",
            y="متوسط التحميل (Mbps)",
            color="الفترة",
            text="متوسط التحميل (Mbps)",
            color_discrete_map={
                "ساعات الذروة (18:00–23:00)": "#dc2626",
                "خارج الذروة (بقية اليوم)": "#0284c7",
            },
            title="مقارنة متوسط سرعة التحميل بين الذروة وبقية اليوم",
        )
        fig_p_comp.update_traces(textposition="outside")
        st.plotly_chart(style_rtl_fig(fig_p_comp, zoom_scale=ui_zoom), use_container_width=True)

    st.markdown(
        f"""
        <div class="rtl-card">
            <h4>قراءة مقارنة سريعة</h4>
            <ul>
                <li><strong>مقارنة الذروة ببقية اليوم:</strong> متوسط التحميل وقت الذروة {peak_mean:.1f} Mbps مقابل {off_mean:.1f} Mbps خارج الذروة.</li>
                <li><strong>القياس الحالي مقابل المتوسط العام:</strong> السرعة الحالية {latest['download_mbps']:.1f} Mbps والكمون الحالي {latest['ping_clean']:.1f} ms مقارنة بمتوسط السجل {df_clean['ping_clean'].mean():.1f} ms.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab1:
    st.markdown("### الفكرة الكبرى: جدولة المهام الحساسة في الساعات الأعلى استقراراً")

    col_sim, col_res = st.columns([1.1, 1.4])
    with col_sim:
        selected_task = st.selectbox("اختر نوع المهمة لاختبار جاهزية الشبكة الآن:", list(TASK_REQUIREMENTS.keys()))
        req = TASK_REQUIREMENTS[selected_task]
        ready_now = (latest["download_mbps"] >= req["min_dl"]) and (latest["ping_clean"] <= req["max_ping"])

        if ready_now:
            st.success(f"**الشبكة جاهزة الآن لتنفيذ: {selected_task}** (الحد المطلوب ≥ {req['min_dl']} Mbps و Ping ≤ {req['max_ping']} ms).")
        else:
            st.warning(f"**تنبيه لـ: {selected_task}** — القراءات الحالية قد تسبب بطئاً أو تقطّعاً مقارنة بالحد الموصى به ({req['min_dl']} Mbps / ≤{req['max_ping']} ms).")

    with col_res:
        good_hours = hourly_df[hourly_df["pred_dl"] >= req["min_dl"]]["hour_label"].tolist()
        best_txt = "، ".join(good_hours[:6]) if good_hours else "الساعات الصباحية المبكرة"
        st.markdown(
            f"""
            <div class="decision-box">
                <h4>التوصية التنفيذية للمستخدم / العميل</h4>
                <ul>
                    <li><strong>أفضل الساعات المتوقعة للمهمة المختارة:</strong> {best_txt}.</li>
                    <li><strong>تجنب فترات الذروة والاختناق:</strong> ترحيل عمليات الرفع الثقيلة خارج الساعات التي يرتفع فيها الكمون أو تتكرر فيها حالات الشذوذ.</li>
                    <li><strong>مراجعة فورية عند الشذوذ:</strong> التحقق من استهلاك الأجهزة المحلية وتقليل التداخل اللاسلكي عند ظهور نقاط شذوذ حمراء.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    fig_hr = px.bar(
        hourly_df,
        x="hour_label",
        y="pred_dl",
        color="congestion_pct",
        color_continuous_scale=["#0284c7", "#f59e0b", "#dc2626"],
        labels={"hour_label": "الساعة", "pred_dl": "السرعة المتوقعة (Mbps)", "congestion_pct": "نسبة الاختناق (%)"},
        title="السرعة المتوقعة (Mbps) ونسبة الاختناق التاريخية عبر ساعات اليوم (00:00 - 23:00)",
    )
    fig_hr.add_hline(y=req["min_dl"], line_dash="dash", line_color="#0f172a", annotation_text=f"الحد المطلوب: {req['min_dl']} Mbps")
    fig_hr.update_layout(xaxis_title="ساعة اليوم", yaxis_title="Mbps")
    st.plotly_chart(style_rtl_fig(fig_hr, zoom_scale=ui_zoom), use_container_width=True)

with tab2:
    st.markdown("### التحليل الاستكشافي واختبار الفرضيات الإحصائية")

    peak_dl = df_clean.loc[df_clean["is_peak_hour"] == 1, "download_mbps"]
    off_dl = df_clean.loc[df_clean["is_peak_hour"] == 0, "download_mbps"]
    if len(peak_dl) > 1 and len(off_dl) > 1:
        t_stat, p_val = stats.ttest_ind(peak_dl, off_dl, equal_var=False)
    else:
        t_stat, p_val = 0.0, 1.0

    st.info(
        f"**اختبار الفرضية (أثر ساعات الذروة 18:00–23:00 على سرعة التحميل):** "
        f"Welch's t = `{t_stat:.2f}` ، p-value = `{p_val:.4f}` — "
        + ("يوجد فرق دال إحصائياً بين ساعات الذروة وبقية اليوم." if p_val < 0.05 else "الفارق غير دال إحصائياً في العينة الحالية ويتضح أكثر مع زيادة القياسات الحقيقية.")
    )

    fig_line = px.line(
        df_clean,
        x="timestamp",
        y="download_mbps",
        markers=True,
        labels={"timestamp": "الوقت", "download_mbps": "سرعة التحميل (Mbps)"},
        title="تطور سرعة التحميل الفعلية عبر الزمن (Mbps)",
    )
    st.plotly_chart(style_rtl_fig(fig_line, zoom_scale=ui_zoom), use_container_width=True)

with tab3:
    st.markdown("### كشف الشذوذ والاختناق عبر Isolation Forest")

    fig_scat = px.scatter(
        df_clean,
        x="ping_clean",
        y="download_mbps",
        color="status_label",
        size="jitter_ms",
        hover_data=["timestamp", "temp_c", "packet_loss_pct"],
        color_discrete_map={"مستقر": "#0284c7", "اختناق / شذوذ": "#dc2626"},
        labels={"ping_clean": "زمن الاستجابة Ping (ms)", "download_mbps": "سرعة التحميل (Mbps)", "status_label": "الحالة"},
        title="العلاقة بين زمن الاستجابة (Ping) وسرعة التحميل مع إبراز نقاط الشذوذ والاختناق",
    )
    st.plotly_chart(style_rtl_fig(fig_scat, zoom_scale=ui_zoom), use_container_width=True)

    st.warning(
        "**حدود النموذج والقياس:** تتأثر القياسات اللحظية بضغط الخادم العام وحالة الشبكة المحلية؛ كما أن الربط مع بيانات الطقس يُستخدم كعامل سياقي داعم للتفسير وليس كسبب وحيد للاختناق."
    )

with tab4:
    st.markdown("### شفافية طبيعة البيانات ومعالجة القيم الناقصة والمتطرفة")
    m1, m2, m3 = st.columns(3)
    m1.metric("إجمالي السجلات", info["rows"])
    m2.metric("قيم ناقصة قبل التنظيف", info["missing_before"])
    m3.metric("قيم ناقصة بعد التنظيف", info["missing_after"])

    st.info(
        "يجمع التطبيق قياسات شبكة حقيقية مباشرة (TCP RTT + اختبار تحميل) مع بيانات طقس حقيقية من Open-Meteo API، "
        "مع إتاحة استيراد CSV وسجل أولي احتياطي معلَن بوضوح. تمت معالجة القيم الناقصة بالاستيفاء الخطي والوسيط وتوثيق القيم المتطرفة عبر IQR."
    )
    st.dataframe(df_clean.tail(15), use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)