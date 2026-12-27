"""Genera index.html: datos por perfil cifrados con AES-GCM (clave PBKDF2 del código)."""
import json, os, base64, sys
HERE = os.path.dirname(os.path.abspath(__file__))
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ITER = 250000
TRAINERS = ["Fernando Gª-Donas","Rodrigo Pino","Moisés González","Martín Echegaray","José Miguel Sánchez"]
PROFILES = [  # id, nombre, rol, entrenador (None = ve todo)
 ("fer","Fernando García-Donas","International Manager","Fernando Gª-Donas"),
 ("dir","Dirección","",None),
 ("rod","Rodrigo Pino","Entrenador","Rodrigo Pino"),
 ("moi","Moisés González","Entrenador","Moisés González"),
 ("mar","Martín Echegaray","Entrenador","Martín Echegaray"),
 ("jm","José Miguel Sánchez","Entrenador","José Miguel Sánchez"),
]
b64 = lambda b: base64.b64encode(b).decode()
def enc(obj, code):
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(code.upper().encode())
    ct = AESGCM(key).encrypt(iv, json.dumps(obj, ensure_ascii=False, separators=(',',':')).encode(), None)
    return {"salt": b64(salt), "iv": b64(iv), "ct": b64(ct)}
data, codes = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
FOTOS = {"Fernando Gª-Donas":"fer","Fernando García-Donas":"fer","Rodrigo Pino":"rod","Moisés González":"moi","Martín Echegaray":"mar","José Miguel Sánchez":"jm","Dirección":"dir"}
FDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos")
photos = {n: "data:image/jpeg;base64," + b64(open(os.path.join(FDIR, k + ".jpg"), "rb").read()) for n, k in FOTOS.items() if os.path.exists(os.path.join(FDIR, k + ".jpg"))}
API = os.environ.get("ICONICO_API", "https://script.google.com/macros/s/AKfycbywqhJIdXqo9lyO0nXI9x8LyExBPVIep0QmmMIG1oxthX_0K2-BVsxujOYhjbd-40Vh/exec")
out = {"iter": ITER, "generated": data["generated"], "api": API, "photos": photos, "profiles": []}
for pid, name, role, ent in PROFILES:
    if pid in ("fer", "dir"): d = {"full": True, "trainers": TRAINERS, "classes": data["classes"], "club": data["club"]}
    if pid == "fer": d["codes"] = codes
    else: d = {"full": False, "trainers": [ent], "classes": [c for c in data["classes"] if c["ent"] == ent], "club": []}
    out["profiles"].append({"id": pid, "name": name, "role": role, "ent": ent, **enc(d, codes[pid])})
logo = "data:image/svg+xml;base64," + b64(open(os.path.join(HERE,"logo_tmp.svg"),"rb").read())
for f, mt in (("logo.png","image/png"),("logo.svg","image/svg+xml"),("logo.webp","image/webp")):
    f = os.path.join(HERE, f)
    if os.path.exists(f): logo = f"data:{mt};base64," + b64(open(f,"rb").read()); break
html = open(sys.argv[3]).read().replace("__LOGO__", logo).replace("__PAYLOAD__", json.dumps(out).replace("<", "\\u003c"))
open(sys.argv[4], "w").write(html); print("ok", len(html))
