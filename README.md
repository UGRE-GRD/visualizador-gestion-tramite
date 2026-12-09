# Visualizador de gestión: Delegaciones y SENAPRED

Visualizador de los tiempos de tramitación de los recursos de emergencia, a partir de la **Matriz de Recursos de Emergencia**. Muestra la duración de cada etapa del proceso, en promedio/mediana y caso a caso por oficio de solicitud.

## Etapas medidas

1. **Emergencia → Oficio de solicitud** (`FECHA INICIO EE` → `FECHA OFICIO`)
2. **Oficio → Resolución de transferencia** (`FECHA OFICIO` → `FECHA RESOLUCIÓN`)
3. **Resolución → Transferencia** (`FECHA RESOLUCIÓN` → `FECHA TRANSF`)

Los tiempos se calculan en días corridos y en días hábiles (lunes a viernes, sin feriados nacionales 2023–2026).

## Archivos

| Archivo | Descripción |
|---|---|
| `index.html` | Dashboard autónomo (filtros, indicadores, gráficos y tabla caso a caso). Es la página publicada en GitHub Pages. |
| `d3.min.js` | Librería D3 v7.9.0 (licencia ISC) usada por los gráficos. |
| `claude-artifact/index.html` | Versión original para el visor de dashboards de Claude. |
| `casos.json` | Datos procesados: un registro por oficio (`ID DOC OFICIO`) con fechas, montos y duración de cada etapa. |
| `prep_casos.py` | Script que lee la hoja `Matriz` del Excel y genera `casos.json`. |

> La Matriz en Excel **no** se incluye en el repositorio.

## Actualizar los datos

```bash
pip install pandas numpy openpyxl
python prep_casos.py "2026 - MATRIZ DE EMERGENCIAS.xlsx" casos.json
```

## Criterios de cálculo

- Un caso = un `ID DOC OFICIO`; si hay varias filas se usa la fecha mínima de cada campo.
- Solo las etapas completas entran en los promedios.
- Etapas con fechas invertidas o con fecha de emergencia anterior a 2015 se marcan como inconsistentes.
- Casos "en curso" se miden hasta la fecha de corte (último `FECHA MOVIMIENTO`).
- Cada Delegación (DPR/DPP) se asigna a su región oficial.

## Ver el visualizador

Publicado en GitHub Pages: https://ugre-grd.github.io/visualizador-gestion-tramite/

Para verlo en local, sirve la carpeta con un servidor web (abrir el archivo directo no permite cargar `casos.json`):

```bash
python -m http.server 8000
# luego abrir http://localhost:8000
```

Los filtros elegidos quedan en la dirección de la página, así que se puede compartir un enlace con una vista filtrada.
