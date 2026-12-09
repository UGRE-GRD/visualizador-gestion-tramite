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
| `index.html` | Página del dashboard (filtros, indicadores, gráficos y tabla caso a caso). |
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

## Nota técnica

`index.html` fue construido para el visor de dashboards de Claude (usa sus estilos y su motor de datos), por lo que al abrirlo directamente en un navegador no se verá completo. Para publicarlo en GitHub Pages se necesitaría una versión autónoma.
