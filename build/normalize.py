import json, sys, re
from datetime import datetime
from zoneinfo import ZoneInfo
CLIENTS = json.load(open('clients.json'))  # {id_pagina_sin_guiones: nombre}
TZ = ZoneInfo("Europe/Madrid")
rows = []
for f in sys.argv[1:]:
    rows += json.load(open(f))["results"]
def pid(u): return u.rstrip('/').split('/')[-1].split('?')[0].replace('-','')
out = []
for r in rows:
    s, e = r.get("date:Fecha:start"), r.get("date:Fecha:end")
    if not s: continue
    ds = datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(TZ)
    de = datetime.fromisoformat(e.replace('Z','+00:00')).astimezone(TZ) if e else None
    hrs = round((de-ds).total_seconds()/3600, 2) if de else 0
    tipos = json.loads(r.get("Tipo de clase") or "[]")
    tipo = tipos[0] if tipos else ""
    franja = "V-D" if "V-D" in tipo else ("L-J" if "L-J" in tipo else ("V-D" if ds.weekday()>=4 else "L-J"))
    clientes = [CLIENTS.get(pid(u), "") for u in json.loads(r.get("Agencia / Cliente") or "[]")]
    clientes = [c for c in clientes if c]
    for ent in json.loads(r.get("Entrenador") or "[]") or [""]:
        rate = 100 if ent=="Martín Echegaray" else (20 if franja=="V-D" else 15)
        out.append({
            "id": pid(r["url"])+"-"+re.sub(r'\W','',ent)[:6],
            "t": r.get("Evento") or "",
            "s": ds.isoformat(), "e": de.isoformat() if de else None,
            "st": r.get("Estado") or "Pendiente de confirmación",
            "ent": ent, "tipo": tipo, "mod": "Grupal" if tipo.startswith("GRUPAL") else "Particular",
            "fr": franja, "h": hrs, "pago": round(hrs*rate,2),
            "cli": clientes, "pais": r.get("País de origen") or "", "jug": r.get("Nº jugadores"),
            "notas": r.get("Notas") or "", "lugar": "Icónico Sports & Social"})
out.sort(key=lambda x: x["s"])
club = [{"mes":m,"ent":en,"serv":sv,"tot":t} for m,en,sv,t in json.load(open("club.json"))]
json.dump({"generated": datetime.now(TZ).isoformat(timespec='minutes'), "classes": out, "club": club}, open("data.json","w"), ensure_ascii=False)
print(len(out), "filas")
