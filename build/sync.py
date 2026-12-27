"""Sincronización Notion -> app.
Uso: python3 build/sync.py <carpeta_de_trabajo>
La carpeta debe contener (sacados de Notion, nunca se suben al repo):
  cal_*.json     filas del 📅 Calendario (formato {"results":[...]}), solo clases INT
  clients.json   {id_pagina_sin_guiones: nombre} de 🏢 Agencias & Clientes
  club.json      [[mes, entrenador, servicio, total], ...] de ⏱️ Sesiones & Horas
  codes.json     {"fer":..., "dir":..., ...}
Genera index.html en la raíz del repo solo si los datos han cambiado.
Imprime CHANGED o UNCHANGED.
"""
import sys, os, json, hashlib, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
W = os.path.abspath(sys.argv[1]); os.chdir(W)
cal = sorted(glob.glob('cal_*.json'))
subprocess.run([sys.executable, os.path.join(HERE, 'normalize.py'), *cal], check=True)
d = json.load(open('data.json'))
src = b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('template.html', 'build.py', 'pwa_wrap.py'))
h = hashlib.sha256(json.dumps({k: v for k, v in d.items() if k != 'generated'}, sort_keys=True, ensure_ascii=False).encode() + src).hexdigest()
hf = os.path.join(HERE, 'last_hash.txt')
old = open(hf).read().strip() if os.path.exists(hf) else ''
force = os.environ.get('FORCE') == '1'
if h == old and not force:
    print('UNCHANGED'); sys.exit(0)
subprocess.run([sys.executable, os.path.join(HERE, 'build.py'), 'data.json', 'codes.json', os.path.join(HERE, 'template.html'), 'index.tmp.html'], check=True)
subprocess.run([sys.executable, os.path.join(HERE, 'pwa_wrap.py'), 'index.tmp.html', os.path.join(ROOT, 'index.html')], check=True)
open(hf, 'w').write(h + '\n')
print('CHANGED', len(d['classes']), 'clases')
