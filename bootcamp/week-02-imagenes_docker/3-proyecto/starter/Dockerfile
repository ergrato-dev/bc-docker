# --- Etapa 1: dependencias de producción ---

# TODO 2: parte de node:24.24.0-alpine y llama a esta etapa deps.

# TODO 3: trae pnpm desde ghcr.io/pnpm/pnpm:12.30.1-alpine y enlázalo en /usr/local/bin.

# TODO 4: copia package.json y pnpm-lock.yaml, e instala solo las dependencias de producción,
#         obedeciendo al lock.

# --- Etapa 2: imagen final ---

# TODO 5: empieza otra vez desde node:24.24.0-alpine. Copia node_modules desde la etapa deps
#         y después package.json y src/.

# TODO 6: recibe la versión como ARG APP_VERSION y déjala en ENV y en una LABEL con el nombre
#         del estándar OCI. Piensa en qué línea va para no romper la caché.

# TODO 7: usuario sin privilegios, por número, y el puerto documentado.

# TODO 8: comprobación de salud contra /health, y arranque en forma exec.
