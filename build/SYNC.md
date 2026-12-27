# Actualización automática Notion → app

Pasos para la tarea programada (o para hacerlo a mano). Trabaja en una carpeta temporal, p. ej. `/tmp/w`.
**Nunca** subas al repositorio los JSON de Notion, `clients.json`, `club.json` ni `codes.json` (ya están en .gitignore).

## 1. Calendario (solo clases particulares y grupales)
Notion, data source `collection://42bbbb61-18ac-8147-aacf-000bdfdf6899` (📅 Calendario), modo SQL,
en páginas de 100 con `LIMIT 100 OFFSET n` hasta que `has_more` sea false:

```sql
SELECT url, "Evento", "Estado", "Entrenador", "Tipo de clase", "Agencia / Cliente", "Notas", "Nº jugadores",
       "País de origen", "date:Fecha:start", "date:Fecha:end"
FROM "collection://42bbbb61-18ac-8147-aacf-000bdfdf6899"
WHERE ("Tipo de clase" LIKE '%PARTICULAR INT%' OR "Tipo de clase" LIKE '%GRUPAL INT%')
ORDER BY "date:Fecha:start" LIMIT 100 OFFSET 0
```
Guarda cada página como `cal_001.json`, `cal_002.json`… con la forma `{"results":[...]}`.

## 2. Clientes
`collection://42bbbb61-18ac-814f-a6b0-000b4888cfd0`: `SELECT url, "Nombre" FROM ...` →
`clients.json` = `{ "<id de la url sin guiones>": "<Nombre>" }` (el id es lo que va tras `/p/`).

## 3. Facturación del club
`collection://42cbbb61-18ac-811b-a416-000b4097def1` (⏱️ Sesiones & Horas):
```sql
SELECT substr(coalesce("date:Fecha facturación:start","date:Fecha:start"),1,7) AS mes,
       coalesce("Entrenador",'') AS ent, "Servicio" AS serv,
       round(sum("Precio €/h/jug" * "Nº jugadores" * "Cantidad"),2) AS total
FROM "collection://42cbbb61-18ac-811b-a416-000b4097def1" GROUP BY mes, ent, serv ORDER BY mes
```
→ `club.json` = `[[mes, ent, serv, total], ...]`

## 4. Códigos
`codes.json` con los códigos de acceso de cada perfil (`fer`, `dir`, `rod`, `moi`, `mar`, `jm`).
Los códigos vienen en las instrucciones privadas de la tarea programada; no se escriben nunca en este repositorio.

## 5. Generar y publicar
```
python3 build/sync.py /tmp/w
```
- `UNCHANGED` → no hay que hacer nada.
- `CHANGED` → `git add index.html build/last_hash.txt && git commit -m "Datos de Notion <fecha>" && git push`.

Si el servidor de perfiles está activo, exporta antes `ICONICO_API=<url /exec>` para que la app lo use.
