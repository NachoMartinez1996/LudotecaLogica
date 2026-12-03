# Ludoteca Lógica

Portal instalable de juegos de lógica. v1.0.0. Sin dependencias, servidores propios ni Firebase. Numeritos y SudokuLab conservan sus URLs, código, ámbito PWA y datos.

## Publicación en GitHub Pages
1. Crear un repositorio público `LudotecaLogica` e inicializarlo con un README.
2. Subir el contenido de esta carpeta a la raíz de `main` (no la carpeta contenedora).
3. Settings → Pages → Deploy from a branch → main → /(root) → Save.
4. Abrir la URL que indique Pages. El nombre esperado es `https://nachomartinez1996.github.io/LudotecaLogica/`.

## Uso offline y actualizaciones
La primera visita requiere conexión y que termine la instalación del service worker. El portal conserva solo su propia interfaz; cada juego debe prepararse por separado y depende de su propio service worker. El navegador puede abrir un juego en otra ventana al salir del ámbito del portal instalado. El multijugador requiere internet. No se borran cachés de otras aplicaciones. El portal no puede garantizar que un juego externo esté guardado offline; tampoco lee sus datos.

Las nuevas versiones se descargan en segundo plano y esperan una decisión explícita, salvo que todos los clientes anteriores se cierren (comportamiento normal del ciclo de vida de service workers). No hay recarga automática de una ventana que no haya pulsado Actualizar. Más tarde oculta el aviso hasta una nueva sesión o una actualización distinta. El botón Instalar ofrece el prompt cuando está disponible, o instrucciones del navegador.

## Agregar juegos
Editar `games.js` con una nueva entrada que contenga id, title, category, description, url, theme, illustration y tags. No hay que modificar ninguno de los juegos existentes. Se pueden reutilizar las ilustraciones `digits` y `sudoku`; otros valores usan una ilustración genérica. `cyan` y `green` son los temas actuales.

## Publicar una versión
Cambiar la versión en index.html (CSS/JS y etiqueta visible), app.js (import de games.js), sw.js (caché y URLs de los recursos) y README. Hacer un commit de todos los archivos juntos. No cambiar únicamente la versión visible.

## Probar localmente
`python3 -m http.server 8000` y abrir `http://localhost:8000/`. Para las pruebas automáticas: instalar Python Playwright y Chromium, y ejecutar `python tests/smoke.py` desde la raíz. Las pruebas usan un servidor temporal y no acceden a los juegos de producción.
