# Hoja de ruta — Ludoteca Lógica

## Revisión PWA del 13/12/2026 · 1.0.10

- [x] Se ajustó el pie para pantallas angostas. El catálogo no guarda partidas ni datos personales que deban restaurarse.
- [x] Pruebas locales con datos ficticios. Catálogo, enlaces, instalación del service worker, actualización voluntaria, postergación y reapertura sin conexión.
- [x] Guía común v1.1, versión visible, caché y novedades comprobadas. En Chromium se probaron los tres temas, la copia de enlace e invitación, los enlaces de contacto sin envío, teclado y foco del diálogo, reapertura sin red y actualización fallida y pospuesta.
- [ ] Instalar en Android e iOS y validar orientación, zoom, lector de pantalla, compartir y apertura de canales externos. Comprobar en el dispositivo la navegación desde el catálogo hacia las aplicaciones instaladas.

Los resultados corresponden a la rama de trabajo. La revisión no modifica las reglas ni los datos de producción.

## Antecedentes del 13/12/2026
- [x] Guía común y control estático incorporados.
- [x] Portal sin conexión, indicador de conexión y actualización con novedades (implementados).
- [ ] Verificar CI, temas, zoom, foco y modo instalado en dispositivos reales.
- [ ] Comprobar búsqueda manual y reapertura de actualización pospuesta.
- No requiere cuentas ni respaldo de partidas: los juegos enlazados gestionan sus propios datos.
