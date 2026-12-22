# -*- coding: utf-8 -*-
"""Padrón de colaboradores para la Matriz de habilidades.
Lee el Excel del sistema «Vacaciones del personal · Todos los trabajadores» (hoja Detalle) y toma SOLO
código, nombre, centro de costo, ocupación y fecha de ingreso. Nada de vacaciones. El Excel nunca va a GitHub.

  python -I cargar_padron.py "<ruta del Excel>"            -> solo revisa
  python -I cargar_padron.py "<ruta del Excel>" --enviar   -> lo deja en espera (mh_carga_espera)
Después Claude lo aplica desde su conexión: select mh_cargar_padron(<id>);  y borra la fila de espera.
Nunca borra ni da de baja a nadie: dice quiénes ya no vienen, para confirmarlo con Christian.
"""
import sys, json, re, warnings, datetime, unicodedata, urllib.request
from collections import Counter
import openpyxl
warnings.filterwarnings('ignore')
SB = 'https://xxfufpddgoyhbotjmaiy.supabase.co'
KEY = 'sb_publishable_1g-n6UT70EUlNAo8Lyc04w_jKR4LpXZ'

TILDES = {'Produccion': 'Producción', 'Mecanica': 'Mecánica', 'Ingenieria': 'Ingeniería', 'Almacen': 'Almacén',
          'Logistica': 'Logística', 'Administracion': 'Administración', 'Recuperacion': 'Recuperación', 'RR HH': 'Recursos Humanos'}

def area_txt(s):   # el sistema trae las áreas sin tildes
    for a, b in TILDES.items(): s = re.sub(r'\b' + a + r'\b', b, s)
    return s

def n(v):
    s = unicodedata.normalize('NFD', str(v or '')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Z]', '', s.upper())

def fecha(v):
    if isinstance(v, (datetime.datetime, datetime.date)): return v.strftime('%Y-%m-%d')
    m = re.match(r'(\d{2})/(\d{2})/(\d{4})$', str(v or '').strip())
    return f'{m[3]}-{m[2]}-{m[1]}' if m else None

def leer(ruta):
    ws = openpyxl.load_workbook(ruta, data_only=True)['Detalle']
    filas = list(ws.iter_rows())
    for i, f in enumerate(filas):
        t = [n(c.value) for c in f]
        if 'CODTRABAJADOR' in t and 'CENTROCOSTO' in t: break
    else: sys.exit('No encontré los títulos «Cód. Trabajador» y «Centro Costo».')
    col = {k: t.index(v) for k, v in dict(codigo='CODTRABAJADOR', nombre='TRABAJADOR', cc='CENTROCOSTO', oc='OCUPACION', fi='FECINGRESO').items()}
    out, ocultas = [], 0
    for f in filas[i + 1:]:
        g = lambda k: str(f[col[k]].value or '').strip()
        m = re.match(r'(\d+)\s*-\s*(.+)$', g('cc'))
        if not g('codigo') or not m: continue
        if ws.row_dimensions[f[0].row].hidden: ocultas += 1; continue
        out.append(dict(codigo=g('codigo').upper(), nombre=re.sub(r'\s+', ' ', g('nombre')).upper(), area_cod=m[1], area=area_txt(m[2].strip()),
                        ocupacion=re.sub(r'\s+', ' ', g('oc')) or None, fecha_ingreso=fecha(f[col['fi']].value)))
    rep = [k for k, v in Counter(x['codigo'] for x in out).items() if v > 1]
    if rep: sys.exit('Códigos repetidos: ' + ', '.join(rep))
    return out, ocultas

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    F, oc = leer(sys.argv[1])
    print(len(F), 'colaboradores ·', len({x['area_cod'] for x in F}), 'áreas · filas ocultas por filtro:', oc, '· sin fecha:', sum(not x['fecha_ingreso'] for x in F))
    for k, v in sorted(Counter((x['area_cod'], x['area']) for x in F).items()): print('  ', *k, v)
    if '--enviar' in sys.argv:
        d = json.dumps({'archivo': re.split(r'[\\/]', sys.argv[1])[-1], 'usuario': 'CTALEPCIO', 'filas': F}).encode()
        r = urllib.request.Request(SB + '/rest/v1/mh_carga_espera', d, {'Content-Type': 'application/json', 'apikey': KEY, 'Prefer': 'return=minimal'})
        print('En espera:', urllib.request.urlopen(r, timeout=60).status)
