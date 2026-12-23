# Partidos y clasificación del club

Página pública con los partidos y la clasificación de cada equipo, tomados de los PDF de la federación.
Se actualiza sola cada día a la hora elegida.

## Puesta en marcha (una vez)

1. **Crear el repositorio** en GitHub: *New*, nombre (por ejemplo `partidos-club`), **Public**.
2. **Subir los archivos** de esta carpeta, manteniendo la estructura:
   - `index.html`, `equipos.json`, `README.md` en la raíz.
   - `scripts/extraer_partidos.py` y `scripts/actualizar.py` en la carpeta `scripts/`.
   - `.github/workflows/actualizar.yml` (la carpeta `.github` empieza por punto; en la web, usa *Add file › Create new file* y escribe `.github/workflows/actualizar.yml`).
3. **Contraseña de configuración:** en la terminal, `echo -n "tu contraseña" | sha256sum`. Copia el código que sale y pégalo entre las comillas de `HASH_CONTRASENA` en `index.html` (edítalo en GitHub con ✏️ y *Commit changes*).
4. **Activar GitHub Pages:** *Settings › Pages › Deploy from a branch › main › / (root) › Save*. La dirección será `https://TU-USUARIO.github.io/partidos-club/`.
5. **Permisos de la tarea:** *Settings › Actions › General › Workflow permissions › Read and write permissions › Save*.
6. **Token de GitHub (para guardar desde la página):** en GitHub, *Settings › Developer settings › Fine-grained tokens › Generate new token*. Repositorio: **solo** este. Permisos: **Contents: Read and write** y **Actions: Read and write**. Ponle fecha de caducidad y cópialo.
7. **Equipos:** abre ⚙️ Configuración, pon la contraseña y el token, edita los equipos y pulsa **Guardar para todos**. Eso escribe `equipos.json` en el repositorio y lanza la actualización.
8. **Primera carga:** pestaña *Actions › Actualizar partidos › Run workflow*. Así no hay que esperar a la hora programada.

## Cómo funciona

- Cada hora, GitHub ejecuta `scripts/actualizar.py`. Solo actúa a la hora de `equipos.json` (`"hora"`, hora de Madrid) y una vez al día.
- Descarga el PDF de cada equipo (`pdfUrl`), busca el equipo por el nombre que sale en el PDF (`nombrePdf`) y genera `datos.json` con partidos y clasificación.
- La página lee `datos.json`. Si algo falla, aparece en `avisos` dentro de `datos.json`.

## Guardar para todos

- El token se guarda solo en el navegador del administrador. No se sube al repositorio.
- Cualquiera que tenga el token puede cambiar el repositorio, por eso debe ser de este repositorio solamente y con fecha de caducidad.
- «Descargar copia» sirve de respaldo si algo sale mal.
