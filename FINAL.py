import streamlit as st
import pandas as pd
from datetime import date
import os
import plotly.graph_objects as go
from datetime import timedelta
from PIL import Image
import sqlite3
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import pagesizes
from reportlab.lib.units import inch
from reportlab.platypus import TableStyle
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors, pagesizes
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO

# =====================================================
# CONFIGURACIÓN PRINCIPAL
# =====================================================
st.set_page_config(
    page_title="Registro Diario de Producción",
    layout="wide"
)

# =====================================================
# BASE DE DATOS SQLITE
# =====================================================

DB_PATH = "produccion.db"

def crear_tabla():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Zona TEXT,
            Mes TEXT,
            Fecha TEXT,
            Guardia TEXT,
            Responsable TEXT,
            Grupo TEXT,
            Veta TEXT,
            Codigo TEXT,
            Produccion_PM REAL,
            Produccion_PM1 REAL,
            Programado_TN REAL,
            Asistieron INTEGER,
            Faltaron INTEGER,
            Turno_Doble INTEGER,
            Exploracion INTEGER,
            Preparacion INTEGER,
            Servicio INTEGER,
            Explotacion INTEGER,
            Avance REAL,
            Programado_m REAL,
            Equivalente REAL,
            Detalle TEXT
        )
    """)

    conn.commit()
    conn.close()

crear_tabla()

# =====================================================
# ESTILO PARA SCROLL SUAVE Y SIDEBAR
# =====================================================
st.markdown("""
<style>
html {
    scroll-behavior: smooth;
}

/* Fondo del sidebar */
section[data-testid="stSidebar"] {
    background-color: #1F3A5F;
}

/* Texto del dashboard en blanco */
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] a,
section[data-testid="stSidebar"] li {
    color: white !important;
}

/* Quitar subrayado y mantener blanco */
section[data-testid="stSidebar"] a {
    text-decoration: none;
}

/* Hover más claro */
section[data-testid="stSidebar"] a:hover {
    color: #D6E4F0 !important;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# DASHBOARD PRODUCCIÓN (MENÚ CON ANCLAS)
# =====================================================
st.sidebar.markdown("""
## 📊 DASHBOARD PRODUCCIÓN

- [📋 Ingreso producción diaria](#cuestionario)
- [📈 KPI General](#kpi)
- [📊 Gestión de Variables](#gestion)
- [🔎 Búsqueda de Información](#busqueda)
""", unsafe_allow_html=True)



# 1️⃣ CUESTIONARIO INGRESO
# =====================================================
# =====================================================

st.markdown('<div id="cuestionario"></div>', unsafe_allow_html=True)

# ESTILOS CORPORATIVOS
# --------------------------------------------------
st.markdown("""
<style>

/* Fondo general */
.stApp {
    background-color: #f2f2f2;
}

/* Contenedor tipo documento */
.block-container {
    max-width: 1100px;
    padding: 2.5rem 3rem;
    background-color: #ffffff;
    margin-top: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    border-radius: 4px;
}

/* Título principal */
h2 {
    color: #1f3a5f;
    font-weight: 600;
    letter-spacing: 0.5px;
}

/* Subtítulos */
h3 {
    color: #2c4f7c;
    font-weight: 600;
    margin-top: 1.5rem;
}

/* Separadores */
hr {
    border: none;
    border-top: 1px solid #d9d9d9;
    margin: 1.5rem 0;
}

/* Etiquetas */
label {
    font-weight: 500;
    color: #333333;
}

/* Inputs */
input, textarea, select {
    border-radius: 2px !important;
}

/* Botón guardar */
.stButton > button {
    background-color: #1f3a5f;
    color: white;
    font-weight: 600;
    border-radius: 3px;
    padding: 0.5rem 2rem;
}

.stButton > button:hover {
    background-color: #162c47;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# ENCABEZADO
# --------------------------------------------------
col_header_1, col_header_2 = st.columns([4, 1])

with col_header_1:
    st.markdown("""
    <div style="
        background-color:#1f3a5f;
        padding:20px 30px;
        margin:-2.5rem 0 40px -3rem;
        color:white;
        height:100%;
    ">
        <h2 style="margin:0; color:white;">REGISTRO DIARIO DE PRODUCCIÓN</h2>
        <div style="font-size:14px; opacity:0.9;">
            Operación Mina · Control Diario
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_header_2:
    st.markdown("""
    <div style="
        background-color:#1f3a5f;
        padding:20px 30px;
        margin:-2.5rem -3rem 40px 0;
        display:flex;
        justify-content:center;
        align-items:center;
        height:100%;
    ">
    """, unsafe_allow_html=True)

    st.image("bira.png")

    st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# LISTAS DE OPCIONES
# --------------------------------------------------
zonas = ["Mina Alta", "Mina Q ½"]

meses = [
    "Enero","Febrero","Marzo","Abril","Mayo","Junio",
    "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"
]

guardias = ["Guardia 1", "Guardia 2", "Guardia 1 y Guardia 2"]

responsables = [
    "Antonio Coque","Anabel Reyes","Andrea Mena",
    "Armando Flores","Carlos Uchuari","José Paez"
]

grupos = [
    "Arcapamba 1","Arcapamba 2","Asanza","Balzar","Bira",
    "Bira IV","Bira V","Bira VI","Charelo I","Curvasx",
    "Espinosa","Matamoros","Sancho","Trigal"
]

vetas = [
    "Apófisis","Elizabeth","Emilia","Gaby","Josefina",
    "Nicole","Octubrina","Teresa","Teresa Norte",
    "Teresa Sur","Vizcaya"
]

codigos = [
    "A","B","B/M","EX","M","M/B","M/EX",
    "Mina","OC","OC/EX","Otros","Seguridad"
]

# --------------------------------------------------
# FORMULARIO
# --------------------------------------------------
with st.form("registro_produccion"):

    st.subheader("1. Información General")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        zona = st.selectbox("Zona", zonas)
        mes = st.selectbox("Mes", meses)

    with col2:
        fecha = st.date_input("Fecha", value=date.today())
        guardia = st.selectbox("Guardia", guardias)

    with col3:
        responsable = st.selectbox("Responsable", responsables)

    with col4:
        grupo = st.selectbox("Grupo", grupos)

    st.divider()

    st.subheader("2. Frente de Trabajo")
    col5, col6 = st.columns(2)

    with col5:
        veta = st.selectbox("Veta", vetas)

    with col6:
        codigo = st.selectbox("Código de Actividad", codigos)

    st.divider()

    st.subheader("3. Producción Planta")
    col7, col8, col9, col10 = st.columns(4)

    with col7:
        prod_pm = st.number_input("Producción PM (TN)", min_value=0.0, step=0.1)

    with col8:
        prod_pm1 = st.number_input("Producción PM1 (TN)", min_value=0.0, step=0.1)

    with col9:
        programado_tn = st.number_input("Programado (TN/Día)", min_value=0.0, step=0.1)

    with col10:
        equivalente = st.number_input("Equivalente (TN)", min_value=0.0, step=0.1)

    st.divider()

    st.subheader("4. Personal y Actividades")
    col11, col12, col13 = st.columns(3)

    with col11:
        asistieron = st.number_input("Asistieron", min_value=0)
        faltaron = st.number_input("Faltaron", min_value=0)
        turno_doble = st.number_input("Turno Doble", min_value=0)

    with col12:
        exploracion = st.number_input("Exploración", min_value=0)
        preparacion = st.number_input("Preparación", min_value=0)
        servicio = st.number_input("Servicio", min_value=0)

    with col13:
        explotacion = st.number_input("Explotación", min_value=0)

    st.divider()

    st.subheader("5. Avances")
    col14, col15 = st.columns(2)

    with col14:
        avance_m = st.number_input("Avance Ejecutado (m)", min_value=0.0, step=0.1)

    with col15:
        programado_m = st.number_input("Avance Programado (m)", min_value=0.0, step=0.1)

    st.divider()

    st.subheader("6. Observaciones")
    detalle = st.text_area("Detalle Operativo", height=100)

    submitted = st.form_submit_button("Guardar Registro")

# --------------------------------------------------
# GUARDADO DE INFORMACIÓN
# --------------------------------------------------
if submitted:

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO registros (
            Zona, Mes, Fecha, Guardia, Responsable, Grupo,
            Veta, Codigo, Produccion_PM, Produccion_PM1,
            Programado_TN, Asistieron, Faltaron, Turno_Doble,
            Exploracion, Preparacion, Servicio, Explotacion,
            Avance, Programado_m, Equivalente, Detalle
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        zona, mes, str(fecha), guardia, responsable, grupo,
        veta, codigo, prod_pm, prod_pm1,
        programado_tn, asistieron, faltaron, turno_doble,
        exploracion, preparacion, servicio, explotacion,
        avance_m, programado_m, equivalente, detalle
    ))

    conn.commit()
    conn.close()

    st.success("Registro guardado en base de datos correctamente")

# 2️⃣ KPI GENERAL
# =====================================================
# =====================================================

st.markdown('<div id="kpi"></div>', unsafe_allow_html=True)

# ESTILOS CSS
# --------------------------------------------------
st.markdown("""
<style>
body {
    background-color: #F5F7FA;
}
.header {
    background-color: #1F3A5F;
    padding: 25px;
    border-radius: 6px;
    color: white;
}
.subheader {
    color: #D6E4F0;
}
.kpi-card {
    background-color: white;
    padding: 15px;
    border-radius: 8px;
    box-shadow: 0px 2px 6px rgba(0,0,0,0.08);
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CARGA DE DATOS
# --------------------------------------------------
@st.cache_data
def load_data():
    path = "kpi2025.xlsx"
    df = pd.read_excel(path)
    return df

df = load_data()

# --------------------------------------------------
# LIMPIEZA DE FECHA
# --------------------------------------------------
df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")
df = df.dropna(subset=["Fecha"])
df = df.sort_values("Fecha")

# --------------------------------------------------
# ÚLTIMAS 2 SEMANAS
# --------------------------------------------------
fecha_max = df["Fecha"].max()
fecha_inicio = fecha_max - timedelta(days=13)

df_2w = df[(df["Fecha"] >= fecha_inicio) & (df["Fecha"] <= fecha_max)]

# --------------------------------------------------
# KPIs
# --------------------------------------------------
prod_pm = df_2w["Producción planta (TN) PM"].sum()
prod_pm1 = df_2w["Producción planta (TN) PM1"].sum()
prod_total = prod_pm + prod_pm1

c1, c2, c3 = st.columns(3)

c1.metric("Producción PM (TN)", f"{prod_pm:,.0f}")
c2.metric("Producción PM1 (TN)", f"{prod_pm1:,.0f}")
c3.metric("Producción Total (TN)", f"{prod_total:,.0f}")

st.markdown("---")

# ==================================================
# ==================================================
# GRÁFICA 1: PRODUCCIÓN DIARIA PM vs PM1 (ÚLTIMO AÑO)
# ==================================================

# Definir rango de último año
fecha_max = df["Fecha"].max()
fecha_inicio_year = fecha_max - timedelta(days=365)

df_1y = df[(df["Fecha"] >= fecha_inicio_year) & (df["Fecha"] <= fecha_max)]

# Agrupar por día
df_day = df_1y.groupby("Fecha", as_index=False)[
    ["Producción planta (TN) PM", "Producción planta (TN) PM1"]
].sum()

fig1 = go.Figure()

fig1.add_trace(go.Scatter(
    x=df_day["Fecha"],
    y=df_day["Producción planta (TN) PM"],
    mode="lines+markers",
    name="PM",
    line=dict(color="#00C389", width=4, shape="spline"),
    marker=dict(size=6)
))

fig1.add_trace(go.Scatter(
    x=df_day["Fecha"],
    y=df_day["Producción planta (TN) PM1"],
    mode="lines+markers",
    name="PM1",
    line=dict(color="#004C97", width=4, shape="spline"),
    marker=dict(size=6)
))

fig1.update_layout(
    title="Producción Diaria – PM vs PM1 (Último Año)",
    plot_bgcolor="white",
    paper_bgcolor="white",
    height=480,
    legend=dict(orientation="h", y=1.1, x=0.35),
    xaxis=dict(
        gridcolor="#E6E6E6",
        title="Fecha"
    ),
    yaxis=dict(
        gridcolor="#E6E6E6",
        title="Toneladas (TN)"
    )
)

st.plotly_chart(fig1, use_container_width=True)

# ==================================================
# GRÁFICA 2: PRODUCCIÓN EJECUTADA DIARIA
# ==================================================
df_exec = df_2w.groupby("Fecha", as_index=False)[
    ["Producción planta (TN) PM", "Producción planta (TN) PM1"]
].sum()

df_exec["Producción Ejecutada"] = (
    df_exec["Producción planta (TN) PM"] +
    df_exec["Producción planta (TN) PM1"]
)

fig2 = go.Figure()

fig2.add_trace(go.Scatter(
    x=df_exec["Fecha"],
    y=df_exec["Producción Ejecutada"],
    mode="lines+markers",
    name="Producción Ejecutada",
    line=dict(color="#1F3A5F", width=4, shape="spline"),
    marker=dict(size=8)
))

fig2.update_layout(
    title="Producción Ejecutada Diaria – Últimas 2 Semanas",
    plot_bgcolor="white",
    paper_bgcolor="white",
    height=450,
    legend=dict(orientation="h", y=1.1, x=0.4),
    xaxis=dict(gridcolor="#E6E6E6"),
    yaxis=dict(gridcolor="#E6E6E6")
)

st.plotly_chart(fig2, use_container_width=True)

# ==================================================
# TABLA – ÚLTIMO REGISTRO
# ==================================================
st.subheader("📋 Último Registro de Producción")

ultimo = df.tail(1)[[
    "Fecha",
    "Producción planta (TN) PM",
    "Producción planta (TN) PM1",
    "Programado (TN/DIA)"
]]

def estilo_tabla(row):
    return ["background-color: #EAF2FB"] * len(row)

st.dataframe(
    ultimo.style
        .apply(estilo_tabla, axis=1)
        .format({
            "Producción planta (TN) PM": "{:,.0f}",
            "Producción planta (TN) PM1": "{:,.0f}",
            "Programado (TN/DIA)": "{:,.0f}"
        }),
    use_container_width=True
)



# 3️⃣ GESTIÓN DE VARIABLES
# =====================================================
# =====================================================

st.markdown('<div id="gestion"></div>', unsafe_allow_html=True)

# =====================================================
# =====================================================
# ESTILOS CSS (VERSIÓN FINAL ESTABLE)
# =====================================================
st.markdown("""
<style>

    /* ================= APP GENERAL ================= */
    .stApp {
        background-color: #F5F7FA;
    }

    /* Ocultar header superior de Streamlit */
    header[data-testid="stHeader"] {
        visibility: hidden;
    }

    /* ================= SIDEBAR ================= */
    section[data-testid="stSidebar"] {
        background-color: #1F3A5F;
    }

    /* Texto del sidebar */
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p {
        color: white;
        font-weight: 500;
    }

    /* ================= INPUTS SOLO SIDEBAR ================= */
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] select,
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] textarea {
        color: black !important;
        background-color: white !important;
    }

    /* Selectbox visual container */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        color: black !important;
        background-color: white !important;
    }

    /* ================= BOTONES ================= */
    .stButton>button {
        background-color: #1F3A5F;
        color: white;
        border-radius: 6px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }

    .stButton>button:hover {
        background-color: #2F5D8A;
        color: white;
    }

    /* ================= TÍTULOS ================= */
    h1, h2, h3 {
        color: #1F3A5F;
    }

    /* ===================================================== */
    /* ================= FIX COMPLETO DATEPICKER ================= */
    /* ===================================================== */

    /* Mantener calendario encima de todo */
    div[data-baseweb="popover"] {
        z-index: 9999 !important;
    }

    /* Restaurar tamaño natural */
    div[data-baseweb="calendar"] {
        width: auto !important;
        height: auto !important;
    }

    /* Restaurar header (mes y año) */
    div[data-baseweb="calendar"] header {
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        visibility: visible !important;
    }

    /* Restaurar dropdown de mes y año */
    div[data-baseweb="calendar"] select {
        display: inline-block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }

</style>
""", unsafe_allow_html=True)

# =====================================================
# CARGA DE DATOS
# =====================================================
RUTA_EXCEL = "kpi2025.xlsx"

@st.cache_data
def cargar_datos():
    df = pd.read_excel(RUTA_EXCEL)
    df['Fecha'] = pd.to_datetime(df['Fecha'])
    return df

df = cargar_datos()

# =====================================================
# REGLAS DE NEGOCIO
# =====================================================
VARIABLES_PROMEDIO = [
    'Asistieron',
    'Faltaron',
    'Turno doble',
    'Programado (TN/DIA)'
]

# =====================================================
# SIDEBAR – CONFIGURACIÓN
# =====================================================
st.sidebar.header("🎛️ Configuración")

fecha_min = df['Fecha'].min()
fecha_max = df['Fecha'].max()

rango_fechas = st.sidebar.date_input(
    "📅 Rango de fechas",
    [fecha_min, fecha_max],
    min_value=fecha_min,
    max_value=fecha_max
)

columnas_numericas = df.select_dtypes(include=['int64', 'float64']).columns

var_barra = st.sidebar.selectbox(
    "📊 Variable Barras (eje izquierdo)",
    columnas_numericas
)

var_linea = st.sidebar.selectbox(
    "📈 Variable Línea (eje derecho)",
    columnas_numericas,
    index=1 if len(columnas_numericas) > 1 else 0
)

agrupacion = st.sidebar.selectbox(
    "🗂️ Agrupar por",
    ["Diario", "Mensual"]
)

boton = st.sidebar.button("🚀 Generar gráfica")

# =====================================================
# FILTRADO Y AGREGACIÓN CORRECTA
# =====================================================
@st.cache_data
def filtrar_y_agrupar(df, ini, fin, var1, var2, agrupacion):
    df_f = df[
        (df['Fecha'] >= pd.to_datetime(ini)) &
        (df['Fecha'] <= pd.to_datetime(fin))
    ].copy()

    if agrupacion == "Mensual":
        df_f['Periodo'] = df_f['Fecha'].dt.to_period('M').dt.to_timestamp()
    else:
        df_f['Periodo'] = df_f['Fecha']

    def regla(variable):
        return 'mean' if variable in VARIABLES_PROMEDIO else 'sum'

    df_group = (
        df_f
        .groupby('Periodo')
        .agg({
            var1: regla(var1),
            var2: regla(var2)
        })
        .reset_index()
    )

    return df_group

# =====================================================
# GRÁFICA COMBINADA
# =====================================================
if boton:
    data = filtrar_y_agrupar(
        df,
        rango_fechas[0],
        rango_fechas[1],
        var_barra,
        var_linea,
        agrupacion
    )

    fig = go.Figure()

    # Barras
    fig.add_bar(
        x=data['Periodo'],
        y=data[var_barra],
        name=var_barra,
        marker_color='#2F9EDC'
    )

    # Línea
    fig.add_scatter(
        x=data['Periodo'],
        y=data[var_linea],
        name=var_linea,
        yaxis='y2',
        mode='lines+markers',
        line=dict(width=3),
        marker=dict(size=8)
    )

    fig.update_layout(
        height=520,
        xaxis_title="Periodo",
        yaxis_title=var_barra,
        yaxis2=dict(
            title=var_linea,
            overlaying='y',
            side='right'
        ),
        legend=dict(
            orientation="h",
            y=1.08,
            x=1,
            xanchor="right"
        )
    )

    st.plotly_chart(fig, use_container_width=True)

    with st.expander("📋 Datos usados en la gráfica"):
        st.dataframe(data)

# 4️⃣ BÚSQUEDA DE INFORMACIÓN
# =====================================================
# =====================================================

st.markdown('<div id="busqueda"></div>', unsafe_allow_html=True)

# ESTILOS CSS (FORMATO TIPO REPORTE)
# --------------------------------------------------
st.markdown("""
<style>
body {
    background-color: #f4f6f8;
}

.header {
    background-color: #1f3b5c;
    padding: 30px;
    border-radius: 6px;
    margin-bottom: 25px;
}

.header h1 {
    color: white;
    font-size: 36px;
    margin-bottom: 5px;
}

.header p {
    color: #d6e1ec;
    font-size: 16px;
}

.search-box {
    margin-bottom: 20px;
}

.dataframe {
    border-radius: 8px;
}

thead tr th {
    background-color: #1f3b5c !important;
    color: white !important;
    font-weight: bold;
    text-align: center;
}

tbody tr:nth-child(even) {
    background-color: #f0f4f8;
}

tbody tr:hover {
    background-color: #dbe7f3;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CARGA DE DATOS DESDE EXCEL
# --------------------------------------------------
@st.cache_data
def load_data():
    file_path = "kpi2025.xlsx"
    df = pd.read_excel(file_path)
    return df

df = load_data()

# --------------------------------------------------
# BUSCADOR POR PALABRAS CLAVE
# --------------------------------------------------
st.markdown("### 🔍 Búsqueda por palabras clave")

search = st.text_input(
    "Escriba cualquier palabra (Zona, Mes, Responsable, Veta, Código, Grupo, etc.)",
    placeholder="Ejemplo: Mina Alta, Enero, Bira, Antonio, Apófisis, A"
)

if search:
    search = search.lower()
    filtered_df = df[
        df.apply(
            lambda row: row.astype(str)
            .str.lower()
            .str.contains(search)
            .any(),
            axis=1
        )
    ]
else:
    filtered_df = df

# --------------------------------------------------
# RESULTADOS
# --------------------------------------------------
st.markdown("### 📊 Resultados del Registro")

st.write(f"**Registros encontrados:** {len(filtered_df)}")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# =====================================================
# 📥 DESCARGA BASE DE DATOS
# =====================================================

st.markdown("---")
st.markdown("## 📥 Descargar Base de Datos")

conn = sqlite3.connect(DB_PATH)
df_db = pd.read_sql("SELECT * FROM registros", conn)
conn.close()

if not df_db.empty:

    df_db["Fecha"] = pd.to_datetime(df_db["Fecha"])

    col1, col2 = st.columns(2)

    with col1:
        fecha_inicio = st.date_input("Fecha inicio descarga", df_db["Fecha"].min())
        fecha_fin = st.date_input("Fecha fin descarga", df_db["Fecha"].max())

        df_filtrado = df_db[
            (df_db["Fecha"] >= pd.to_datetime(fecha_inicio)) &
            (df_db["Fecha"] <= pd.to_datetime(fecha_fin))
        ]

    with col2:
        output = BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df_filtrado.to_excel(writer, index=False, sheet_name='Produccion')

        st.download_button(
            label="⬇ Descargar Excel",
            data=output.getvalue(),
            file_name="base_produccion.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
else:
    st.info("No hay registros en la base de datos todavía.")

# =====================================================
