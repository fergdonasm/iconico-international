# Icónico International App

App instalable (PWA) para entrenadores y dirección del área internacional de Icónico Sports & Social:
calendario de clases, estado (pendiente / confirmada / impartida) y facturación por horas.

- `index.html`: la app. Los datos de cada perfil van cifrados (AES-GCM, clave derivada del código con PBKDF2).
- `build/`: plantilla y scripts para regenerar la app a partir de Notion.
  1. `normalize.py cal_*.json` → `data.json` (necesita `clients.json` y `club.json`, no se suben).
  2. `build.py data.json codes.json template.html index.tmp.html`
  3. `pwa_wrap.py index.tmp.html ../index.html`

Los datos en claro y los códigos no se suben nunca a este repositorio.
