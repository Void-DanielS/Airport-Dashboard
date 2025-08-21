from flask import Flask, render_template, request, jsonify, make_response
import pyodbc
import pandas as pd
from datetime import date, datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots

app = Flask(__name__)

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=172.1.23.140;"
    "DATABASE=VuelosDB;"
    "UID=SQL_B_04"
    "PWD=000310205"
    "Trusted_Connection=no;"
    "MultipleActiveResultSets=True;"
)

def get_conn():
    return pyodbc.connect(CONN_STR)

@app.route("/")
def index():
    today = date.today().strftime("%Y-%m-%d")
    return render_template("index.html", today=today)

@app.route("/api/flights")
def api_flights():
    raw = request.args.get("date", "")  # esperamos "YYYY-MM-DD"
    try:
        # Validamos el formato
        dt = datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        return jsonify(error="Fecha inválida, use YYYY-MM-DD"), 400

    # Usamos el objeto date; ODBC lo convierte a DATE sin ambigüedad
    sql_date = dt.date()

    sql = """
      SELECT
        fl.flight_ID,
        fl.[Departure Date & Time] AS departure,
        s.[Source Name]            AS source,
        d.[Destination Name]       AS destination,
        a.Airline                  AS airline,
        se.Seasonality             AS season
      FROM [dbo].['The Flights$'] AS fl
      JOIN [dbo].[Airport_source$]      AS s ON fl.SourdeID       = s.Source_ID
      JOIN [dbo].[Airport_destination$] AS d ON fl.destination_ID = d.destination_ID
      JOIN [dbo].[Airline$]             AS a ON fl.Id_airline     = a.Id_airline
      JOIN [dbo].[Seasonality$]         AS se ON fl.Season_ID      = se.Season_ID
      WHERE CONVERT(date, fl.[Departure Date & Time]) = ?
      ORDER BY fl.[Departure Date & Time];
    """

    # Cada petición abre su propia conexión
    with get_conn() as conn:
        df = pd.read_sql(sql, conn, params=[sql_date])

    # Formateamos la hora y renombramos las columnas restantes
    df["Hora"] = pd.to_datetime(df["departure"]).dt.strftime("%H:%M")
    out = (
      df[["Hora", "flight_ID", "source", "destination", "airline", "season"]]
      .rename(columns={
        "flight_ID":  "Vuelo",
        "source":     "Origen",
        "destination":"Destino",
        "airline":    "Aerolínea",
        "season":     "Estacionalidad"
      })
      .to_dict(orient="records")
    )

    resp = make_response(jsonify(out))
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.route("/api/routes")
def api_routes():
    raw = request.args.get("date", "")
    try:
        dt = datetime.strptime(raw, "%Y/%m/%d")
    except ValueError:
        return jsonify(error="Fecha inválida, use YYYY/MM/DD"), 400
    sql_date = dt.strftime("%Y/%m/%d")

    sql = """
      SELECT
        fl.[Departure Date & Time] AS departure,
        s.Latitude                AS src_lat,
        s.Longitude               AS src_lon,
        s.[Source Name]           AS src_name,
        d.Latitude                AS dst_lat,
        d.Longitude               AS dst_lon,
        d.[Destination Name]      AS dst_name
      FROM [dbo].['The Flights$'] AS fl
      INNER JOIN [dbo].[Airport_source$]      AS s
        ON fl.SourdeID = s.Source_ID
      INNER JOIN [dbo].[Airport_destination$] AS d
        ON fl.destination_ID = d.destination_ID
      WHERE CONVERT(date, fl.[Departure Date & Time]) = ?
      ORDER BY fl.[Departure Date & Time];
    """

    with get_conn() as conn:
        df = pd.read_sql(sql, conn, params=[sql_date])

    df["time"] = pd.to_datetime(df["departure"]).dt.strftime("%H:%M")
    out = df[[
        "src_lat","src_lon","src_name",
        "dst_lat","dst_lon","dst_name","time"
    ]].to_dict(orient="records")

    resp = make_response(jsonify(out))
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.route("/api/stats/airlines")
def api_stats_airlines():
    sql = """
      SELECT
        a.Airline   AS Aerolínea,
        COUNT(*)     AS TotalVuelos
      FROM [dbo].['The Flights$'] AS fl
      JOIN [dbo].[Airline$]       AS a
        ON fl.Id_airline = a.Id_airline
      GROUP BY
        a.Airline
      ORDER BY
        TotalVuelos DESC;
    """
    with get_conn() as conn:
        df = pd.read_sql(sql, conn)
    # Devolvemos JSON listo para el frontend
    resp = make_response(jsonify(df.to_dict(orient="records")))
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.route("/api/stats/timeseries")
def api_stats_timeseries():
    # Espera parámetros year=YYYY y month=MM
    raw_year  = request.args.get("year",  "")
    raw_month = request.args.get("month", "")
    # Validación básica
    try:
        y = int(raw_year)
        m = int(raw_month)
        assert 1 <= m <= 12
    except:
        return jsonify(error="Use parámetros ?year=YYYY&month=MM"), 400

    sql = """
      SELECT
        DATEPART(day, fl.[Departure Date & Time]) AS Día,
        COUNT(*)                                    AS TotalVuelos
      FROM [dbo].['The Flights$'] AS fl
      WHERE YEAR(fl.[Departure Date & Time])  = ?
        AND MONTH(fl.[Departure Date & Time]) = ?
      GROUP BY DATEPART(day, fl.[Departure Date & Time])
      ORDER BY DATEPART(day, fl.[Departure Date & Time]);
    """
    with get_conn() as conn:
        df = pd.read_sql(sql, conn, params=[y, m])

    # Convertimos a JSON
    out = df.to_dict(orient="records")
    resp = make_response(jsonify(out))
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.route("/api/stats/classes")
def api_stats_classes():
    airline = request.args.get("airline", None)

    base_sql = """
      SELECT
        c.Class   AS Clase,
        COUNT(*)  AS TotalVuelos
      FROM [dbo].['The Flights$'] AS fl
      JOIN [dbo].[Class$]         AS c
        ON fl.Class_ID = c.Class_ID
    """
    params = []
    if airline:
        base_sql += " WHERE fl.Id_airline = (SELECT Id_airline FROM [dbo].[Airline$] WHERE Airline = ?)"
        params.append(airline)

    sql = base_sql + """
      GROUP BY
        c.Class
      ORDER BY
        TotalVuelos DESC;
    """

    with get_conn() as conn:
        df = pd.read_sql(sql, conn, params=params)

    resp = make_response(jsonify(df.to_dict(orient="records")))
    resp.headers["Cache-Control"] = "no-store"
    return resp

import numpy as np

@app.route("/api/stats/fares")
def api_stats_fares():
    sql = "SELECT [Base Fare (BDT)] AS fare FROM [dbo].[fares$];"
    with get_conn() as conn:
        df = pd.read_sql(sql, conn)
    # Calculamos histograma con 10 bins
    hist, bins = np.histogram(df["fare"], bins=10)
    return jsonify(counts=hist.tolist(), bins=bins.tolist())

@app.route("/api/stats/toproutes")
def api_stats_toproutes():
    sql = """
      SELECT TOP 10
        s.[Source Name] + ' -> ' + d.[Destination Name] AS Ruta,
        COUNT(*)                                            AS TotalVuelos
      FROM [dbo].['The Flights$'] AS fl
      JOIN [dbo].[Airport_source$]      AS s
        ON fl.SourdeID       = s.Source_ID
      JOIN [dbo].[Airport_destination$] AS d
        ON fl.destination_ID = d.destination_ID
      GROUP BY
        s.[Source Name], d.[Destination Name]
      ORDER BY
        TotalVuelos DESC;
    """
    with get_conn() as conn:
        df = pd.read_sql(sql, conn)
    resp = make_response(jsonify(df.to_dict(orient="records")))
    resp.headers["Cache-Control"] = "no-store"
    return resp

def build_plotly_dashboard():
    # 1) Top-10 rutas
    qr = """
    SELECT TOP 10
      s.[Source Name] + ' -> ' + d.[Destination Name] AS Ruta,
      COUNT(*)                                        AS TotalVuelos
    FROM [dbo].['The Flights$'] AS fl
    JOIN [dbo].[Airport_source$]      AS s ON fl.SourdeID       = s.Source_ID
    JOIN [dbo].[Airport_destination$] AS d ON fl.destination_ID = d.destination_ID
    GROUP BY s.[Source Name], d.[Destination Name]
    ORDER BY TotalVuelos DESC;
    """
    df_routes = pd.read_sql(qr, get_conn())

    # 2) Vuelos por aerolínea
    qa = """
    SELECT
      a.Airline   AS Aerolínea,
      COUNT(*)     AS TotalVuelos
    FROM [dbo].['The Flights$'] AS fl
    JOIN [dbo].[Airline$]       AS a ON fl.Id_airline = a.Id_airline
    GROUP BY a.Airline
    ORDER BY TotalVuelos DESC;
    """
    df_air = pd.read_sql(qa, get_conn())

    # 3) Distribución de clases
    qc = """
    SELECT
      c.Class   AS Clase,
      COUNT(*)  AS TotalVuelos
    FROM [dbo].['The Flights$'] AS fl
    JOIN [dbo].[Class$]         AS c ON fl.Class_ID = c.Class_ID
    GROUP BY c.Class
    ORDER BY TotalVuelos DESC;
    """
    df_cls = pd.read_sql(qc, get_conn())

    # 4) Histograma de tarifas
    qf = "SELECT [Base Fare (BDT)] AS fare FROM [dbo].[fares$];"
    df_fares = pd.read_sql(qf, get_conn())
    hist, bins = np.histogram(df_fares["fare"], bins=10)

    # 5) Heatmap volumen total rutas
    qar = """
    SELECT
      s.[Source Name]      AS Origen,
      d.[Destination Name] AS Destino,
      COUNT(*)             AS TotalVuelos
    FROM [dbo].['The Flights$'] AS fl
    JOIN [dbo].[Airport_source$]      AS s ON fl.SourdeID       = s.Source_ID
    JOIN [dbo].[Airport_destination$] AS d ON fl.destination_ID = d.destination_ID
    GROUP BY s.[Source Name], d.[Destination Name];
    """
    df_all = pd.read_sql(qar, get_conn())
    heatmap = df_all.pivot(index="Origen", columns="Destino", values="TotalVuelos").fillna(0)

    # ——— Construcción de la figura 2×2 ———
    fig = make_subplots(
    rows=2, cols=2,
    column_widths=[0.45, 0.55],  # 45% ancho para Aerolíneas/Clases, 55% para Rutas/Heatmap
    row_heights=[0.35, 0.65],    # 35% alto para fila de barras, 65% para fila pie+heatmap
    horizontal_spacing=0.08,
    vertical_spacing=0.12,
    subplot_titles=(
      "Aerolíneas (por volumen)",
      "Top-10 Rutas",
      "Distribución de Clases",
      "Heatmap Origen→Destino"
    ),
    specs=[[{"type":"xy"}, {"type":"xy"}],
           [{"type":"pie"}, {"type":"heatmap"}]]
)

    # Aerolíneas
    fig.add_trace(
      go.Bar(x=df_air.TotalVuelos, y=df_air.Aerolínea, orientation="h", marker_color="mediumseagreen"),
      row=1, col=1
    )
    # Top rutas
    fig.add_trace(
      go.Bar(x=df_routes.TotalVuelos, y=df_routes.Ruta, orientation="h", marker_color="salmon"),
      row=1, col=2
    )

    # Recorta a 30 caracteres y añade "…" si excede
    rutas_etiquetas = fig.data[1].y
    fig.data[1].y = [
    texto if len(texto) <= 30 else texto[:27] + "…"
    for texto in rutas_etiquetas
]

# Rota un poco para no montar
    fig.update_yaxes(
    tickangle=-20,
    tickfont=dict(size=10),
    row=1, col=2
)




    # Clases
    fig.add_trace(
      go.Pie(labels=df_cls.Clase, values=df_cls.TotalVuelos, hole=0.3),
      row=2, col=1
    )
    # Heatmap
    fig.add_trace(
      go.Heatmap(z=heatmap.values, x=heatmap.columns, y=heatmap.index, colorscale="Viridis"),
      row=2, col=2
    )

    # Márgenes exteriores
    fig.update_layout(
      margin=dict(l=80, r=40, t=80, b=60),
      title_text="Dashboard de Vuelos",
      showlegend=False
    )

# Que cada eje deje espacio automático para sus ticks
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)

    return fig

@app.route("/dashboard")
def dashboard():
    fig = build_plotly_dashboard()
    # renderizamos el HTML completo de Plotly (incluye plotly.js via CDN)
    return fig.to_html(full_html=True, include_plotlyjs='cdn')

if __name__ == "__main__":
    app.run(debug=True)
