"""Añade manifiesto, icono y service worker al index.html generado por build.py."""
import sys
s = open(sys.argv[1]).read()
head = '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="icon" href="icon-192.png">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
if 'rel="manifest"' not in s:
    s = s.replace('<meta name="theme-color"', head + '<meta name="theme-color"', 1)
    s = s.replace('</body>', '<script>if ("serviceWorker" in navigator) { try { navigator.serviceWorker.register("sw.js", {updateViaCache: "none"}).then(r => r.update()).catch(()=>{}); } catch (e) {} }</script>\n</body>', 1)
open(sys.argv[2], 'w').write(s)
