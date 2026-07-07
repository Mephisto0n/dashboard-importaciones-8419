# Sourcing de equipos de intercambio de calor (partida 8419) — Chile

Dashboard interactivo que analiza las importaciones chilenas de equipos de
intercambio de calor (partida arancelaria **8419**) para responder una
decisión de negocio: **desde qué país, por cuál aduana y en qué modo de
transporte conviene traer estos equipos.**

**Fuente:** Servicio Nacional de Aduanas — Declaraciones de Ingreso (DIN),
datos abiertos. Enero 2026.

## Qué muestra

- Valor CIF total, número de operaciones, países de origen y ticket promedio.
- Concentración de proveedor y de punto de entrada (lectura de riesgo de sourcing).
- CIF por país de origen, por aduana y por vía de transporte.
- Evolución diaria del valor importado.

## Correr localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en `http://localhost:8501`.

## Publicar como URL en vivo (Streamlit Community Cloud)

1. Crea un repositorio en GitHub y sube estos archivos (`app.py`,
   `requirements.txt`, `data/`).
2. Entra a https://share.streamlit.io con tu cuenta de GitHub.
3. "New app" → elige el repo → archivo `app.py` → Deploy.
4. Obtienes una URL pública para pegar en Upwork y en "Destacado" de LinkedIn.

## Estructura

```
dashboard-8419/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── importaciones_8419_2026-01.csv   # subconjunto limpio, listo para deploy
```

## Ampliar a un trimestre

Reemplazar el CSV por la unión de enero, febrero y marzo (mismo esquema);
el gráfico diario pasa a mostrar tendencia mensual.
