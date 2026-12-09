# Prepara casos por oficio desde la Matriz de Emergencias y calcula la duración de cada etapa.
import pandas as pd, numpy as np, json, sys, datetime as dt
SRC = sys.argv[1]; OUT = sys.argv[2]
df = pd.read_excel(SRC, sheet_name='Matriz')
df = df[df['NOMBRE REGIÓN'].notna()].copy()
F = {'ee': 'FECHA INICIO EE', 'of': 'FECHA OFICIO', 'res': 'FECHA RESOLUCIÓN', 'tr': 'FECHA TRANSF', 'mov': 'FECHA MOVIMIENTO'}
for k, c in F.items():
    df[k] = pd.to_datetime(df[c], errors='coerce')
CORTE = df['mov'].max().normalize()

# Feriados nacionales de Chile (lun-vie) usados para días hábiles
FER = """2023-01-02 2023-04-07 2023-05-01 2023-06-21 2023-06-26 2023-08-15 2023-09-18 2023-09-19 2023-10-09 2023-10-27 2023-11-01 2023-12-08 2023-12-25
2024-01-01 2024-03-29 2024-05-01 2024-05-21 2024-06-20 2024-07-16 2024-08-15 2024-09-18 2024-09-19 2024-09-20 2024-10-31 2024-11-01 2024-12-25
2025-01-01 2025-04-18 2025-05-01 2025-05-21 2025-06-20 2025-07-16 2025-08-15 2025-09-18 2025-09-19 2025-10-31 2025-12-08 2025-12-25
2026-01-01 2026-04-03 2026-05-01 2026-05-21 2026-06-29 2026-07-16 2026-09-18 2026-10-12 2026-12-08 2026-12-25""".split()
HOL = np.array(FER, dtype='datetime64[D]')

def key(r):
    v = r['ID DOC OFICIO']
    return str(int(v)) if pd.notna(v) else 'fila-' + str(r.name + 2)
df['key'] = df.apply(key, axis=1)

def first(s):
    s = s.dropna(); return s.iloc[0] if len(s) else None
def num(v):
    return None if v is None or pd.isna(v) else (int(v) if float(v).is_integer() else float(v))
def d(x):
    return None if x is None or pd.isna(x) else pd.Timestamp(x).strftime('%Y-%m-%d')
def cal(a, b):
    return int((b - a).days)
def hab(a, b):
    a64 = np.datetime64(pd.Timestamp(a).date()); b64 = np.datetime64(pd.Timestamp(b).date())
    if b64 >= a64: return int(np.busday_count(a64, b64, holidays=HOL))
    return -int(np.busday_count(b64, a64, holidays=HOL))


# Nombres oficiales de región y región de cada Delegación según la división político-administrativa vigente
REG_NORM = {'Provincia de Ñuble': 'Región de Ñuble', 'Región Los Lagos': 'Región de Los Lagos', 'Región del BioBío': 'Región del Biobío'}
DELEG_REGION = {
    'Región de Arica y Parinacota': ['DPR de Arica y Parinacota', 'DPP de Parinacota'],
    'Región de Tarapacá': ['DPR de Tarapacá', 'DPP de Tamarugal'],
    'Región de Antofagasta': ['DPR de Antofagasta', 'DPP de El Loa', 'DPP de Tocopilla'],
    'Región de Atacama': ['DPR de Atacama', 'DPP de Chañaral', 'DPP de Huasco'],
    'Región de Coquimbo': ['DPR de Coquimbo', 'DPP de Choapa', 'DPP de Limarí'],
    'Región de Valparaíso': ['DPR de Valparaíso', 'DPP de Los Andes', 'DPP de Marga Marga', 'DPP de Petorca', 'DPP de Quillota', 'DPP de San Felipe', 'DPP de San Antonio', 'DPP de Isla de Pascua'],
    'Región Metropolitana': ['DPR Metropolitana', 'DPP de Chacabuco', 'DPP de Cordillera', 'DPP de Maipo', 'DPP de Melipilla', 'DPP de Talagante'],
    "Región de O'Higgins": ["DPR de O'Higgins", 'DPP de Cardenal Caro', 'DPP de Colchagua'],
    'Región del Maule': ['DPR del Maule', 'DPP de Cauquenes', 'DPP de Curicó', 'DPP de Linares'],
    'Región de Ñuble': ['DPR de Ñuble', 'DPP de Itata', 'DPP de Punilla'],
    'Región del Biobío': ['DPR del Biobío', 'DPP de Arauco', 'DPP del Biobío'],
    'Región de La Araucanía': ['DPR de La Araucanía', 'DPP de Malleco'],
    'Región de Los Ríos': ['DPR de Los Ríos', 'DPP del Ranco'],
    'Región de Los Lagos': ['DPR de Los Lagos', 'DPP de Chiloé', 'DPP de Osorno', 'DPP de Palena'],
    'Región de Aysén': ['DPR de Aysén', 'DPP de Aysén', 'DPP del Capitán Prat', 'DPP del General Carrera'],
    'Región de Magallanes y Antártica Chilena': ['DPR de Magallanes', 'DPP de Última Esperanza', 'DPP de Tierra del Fuego', 'DPP de la Antártica Chilena'],
}
REGION_DE = {d: reg for reg, ds in DELEG_REGION.items() for d in ds}

rows = []
for k, g in df.groupby('key', sort=False):
    r0 = g.iloc[0]
    ee, of, res, tr = g['ee'].min(), g['of'].min(), g['res'].min(), g['tr'].min()
    estado = first(g['ESTADO RESOLUCIÓN']) or 'Sin estado'
    anulado = estado == 'Trámite Anulado'
    row = {
        'id_oficio': k,
        'n_oficio': num(first(g['NÚMERO OFICIO'])),
        'tipo_institucion': first(g['INSTITUCIÓN']) or 'Sin dato',
        'institucion': first(g['INSTITUCIÓN GRÁFICO']) or 'Sin dato',
        'region': REGION_DE.get(first(g['INSTITUCIÓN GRÁFICO']), REG_NORM.get(first(g['NOMBRE REGIÓN']), first(g['NOMBRE REGIÓN']))),
        'region_matriz': first(g['NOMBRE REGIÓN']),
        'tipo_emergencia': first(g['EMERGENCIAS GRÁFICO']) or 'Sin dato',
        'detalle_emergencia': first(g['TIPO DE EMERGENCIA']),
        'comunas': ', '.join(sorted({str(c) for c in g['COMUNA'].dropna()})),
        'presupuesto': first(g['PRESUPUESTO']) if first(g['PRESUPUESTO']) in ('Efectivo 2026', 'Arrastre 2025') else 'Sin dato',
        'estado': estado,
        'movimiento': first(g['MOVIMIENTOS']),
        'n_resolucion': num(first(g['NÚMERO RESOLUCIÓN'])),
        'monto_solicitado': num(g['MONTO FONDOS SOLICITADOS'].sum(min_count=1)),
        'filas_matriz': len(g),
        'f_emergencia': d(ee), 'f_oficio': d(of), 'f_resolucion': d(res), 'f_transferencia': d(tr),
    }
    for i, (a, b, lbl) in enumerate([(ee, of, 'e1'), (of, res, 'e2'), (res, tr, 'e3')], 1):
        st, dc, dh = None, None, None
        if pd.isna(a):
            st = 'sin_inicio'
        elif lbl == 'e1' and a.year < 2015:
            st = 'inconsistente'
        elif pd.notna(b):
            dc, dh = cal(a, b), hab(a, b)
            st = 'completa' if dc >= 0 else 'inconsistente'
        elif anulado:
            st = 'anulado'
        else:
            st = 'en_curso'; dc, dh = cal(a, CORTE), hab(a, CORTE)
            if dc < 0: st, dc, dh = 'inconsistente', None, None
        row[f'estado_{lbl}'] = st; row[f'{lbl}_dias'] = dc; row[f'{lbl}_habiles'] = dh
    rows.append(row)

code = open(__file__, encoding='utf-8').read()
meta = [
    {'label': 'prep_casos.py', 'value': code, 'type': 'code', 'lang': 'python'},
    {'label': 'Fuente', 'value': '2026 - MATRIZ DE EMERGENCIAS (4).xlsx, hoja Matriz'},
    {'label': 'Fecha de corte (último movimiento registrado)', 'value': CORTE.strftime('%Y-%m-%d')},
    {'label': 'Filas de la Matriz', 'value': str(len(df))},
    {'label': 'Oficios (casos)', 'value': str(len(rows))},
]
json.dump({'rows': rows, 'meta': meta}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
s = pd.DataFrame(rows)
print(CORTE, len(rows))
for e in ['e1', 'e2', 'e3']:
    print(e, s[f'estado_{e}'].value_counts().to_dict())
    c = s[s[f'estado_{e}'] == 'completa']
    print('  prom', round(c[f'{e}_dias'].mean(), 1), 'med', c[f'{e}_dias'].median(), 'hab prom', round(c[f'{e}_habiles'].mean(), 1))
