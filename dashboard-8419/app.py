"""
Dashboard de decisión de sourcing — Importaciones de equipos de intercambio
de calor (partida arancelaria 8419) hacia Chile.

Fuente: Servicio Nacional de Aduanas — Declaraciones de Ingreso (DIN).
Autor: José Luis González Gualdrón.

Ejecutar localmente:   streamlit run app.py
"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------
# Configuración de la página
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Sourcing de intercambiadores de calor · Chile",
    page_icon="🌡️",
    layout="wide",
)

AZUL = "#1f4e79"
PALETA = px.colors.sequential.Blues_r


@st.cache_data
def cargar_datos():
    ruta = Path(__file__).parent / "data" / "importaciones_8419_2026-01.csv"
       df = pd.read_csv(ruta, parse_dates=["fecha"])
    # limpieza cosmética del nombre de mercancía (queda tras el "~")
    df["mercancia"] = (
        df["mercancia"].str.split("~").str[-1].str.strip().str.title()
    )
    return df


df = cargar_datos()

# ----------------------------------------------------------------------
# Encabezado — enmarca la PREGUNTA DE NEGOCIO, no solo los datos
# ----------------------------------------------------------------------
st.title("Sourcing de equipos de intercambio de calor importados a Chile")
st.caption(
    "Partida arancelaria 8419 · Enero 2026 · Fuente: Servicio Nacional de "
    "Aduanas (DIN). Pregunta: ¿desde qué origen, por cuál aduana y en qué "
    "modo de transporte conviene traer estos equipos?"
)

# ----------------------------------------------------------------------
# Filtros
# ----------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    paises = st.multiselect(
        "País de origen",
        sorted(df["pais_origen"].unique()),
        default=[],
        help="Vacío = todos los países",
    )
    vias = st.multiselect(
        "Vía de transporte",
        sorted(df["via_transporte"].unique()),
        default=[],
    )

f = df.copy()
if paises:
    f = f[f["pais_origen"].isin(paises)]
if vias:
    f = f[f["via_transporte"].isin(vias)]

# ----------------------------------------------------------------------
# KPIs
# ----------------------------------------------------------------------
cif_total = f["cif_usd"].sum()
n_ops = len(f)
n_paises = f["pais_origen"].nunique()
ticket = cif_total / n_ops if n_ops else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("CIF total (USD)", f"${cif_total:,.0f}")
c2.metric("Operaciones", f"{n_ops:,}")
c3.metric("Países de origen", n_paises)
c4.metric("Ticket promedio", f"${ticket:,.0f}")

# Insight de concentración — convierte el dato en decisión
if n_ops:
    top_pais = f.groupby("pais_origen")["cif_usd"].sum().sort_values(ascending=False)
    top_adu = f.groupby("aduana")["cif_usd"].sum().sort_values(ascending=False)
    share_pais = top_pais.iloc[0] / cif_total
    share_adu = top_adu.iloc[0] / cif_total
    st.info(
        f"**Concentración:** {top_pais.index[0]} concentra "
        f"{share_pais:.0%} del valor importado y la aduana de "
        f"{top_adu.index[0]} el {share_adu:.0%}. "
        "Alta dependencia de un origen y un punto de entrada = riesgo de "
        "sourcing a evaluar."
    )

st.divider()

# ----------------------------------------------------------------------
# Gráficos
# ----------------------------------------------------------------------
g1, g2 = st.columns(2)

with g1:
    st.subheader("Top 10 países por valor CIF")
    d = (
        f.groupby("pais_origen")["cif_usd"].sum()
        .sort_values(ascending=True).tail(10).reset_index()
    )
    fig = px.bar(d, x="cif_usd", y="pais_origen", orientation="h",
                 color="cif_usd", color_continuous_scale="Blues")
    fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="USD")
    st.plotly_chart(fig, use_container_width=True)

with g2:
    st.subheader("Valor CIF por aduana de ingreso")
    d = (
        f.groupby("aduana")["cif_usd"].sum()
        .sort_values(ascending=True).reset_index()
    )
    fig = px.bar(d, x="cif_usd", y="aduana", orientation="h",
                 color="cif_usd", color_continuous_scale="Blues")
    fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="USD")
    st.plotly_chart(fig, use_container_width=True)

g3, g4 = st.columns(2)

with g3:
    st.subheader("Distribución por vía de transporte")
    d = f.groupby("via_transporte")["cif_usd"].sum().reset_index()
    fig = px.pie(d, values="cif_usd", names="via_transporte", hole=0.5,
                 color_discrete_sequence=PALETA)
    st.plotly_chart(fig, use_container_width=True)

with g4:
    st.subheader("Valor CIF diario (enero)")
    d = f.groupby("fecha")["cif_usd"].sum().reset_index()
    fig = px.area(d, x="fecha", y="cif_usd")
    fig.update_traces(line_color=AZUL, fillcolor="rgba(31,78,121,0.15)")
    fig.update_layout(yaxis_title="USD", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

# ----------------------------------------------------------------------
# Detalle
# ----------------------------------------------------------------------
with st.expander("Ver detalle de operaciones"):
    st.dataframe(
        f[["fecha", "arancel", "mercancia", "pais_origen", "aduana",
           "via_transporte", "cantidad", "cif_usd"]]
        .sort_values("cif_usd", ascending=False),
        use_container_width=True, hide_index=True,
    )

st.caption(
    "Datos abiertos del Servicio Nacional de Aduanas de Chile · "
    "Análisis y visualización: José Luis González Gualdrón"
)
