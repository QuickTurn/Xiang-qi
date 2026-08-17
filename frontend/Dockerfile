# Frontend-Image: zweistufiger Build.
#
# Stufe 1 ("build"): Node baut die statischen Dateien (HTML/JS/CSS) mit Vite.
# Stufe 2: Ein schlankes nginx serviert nur noch das fertige Ergebnis — kein
# Node im finalen Image, dadurch klein und schnell.
#
# Die API-URL wird zur BUILD-Zeit eingebacken (Vite ersetzt import.meta.env.*
# beim Bauen durch feste Strings). Über das Build-Argument VITE_API_URL lässt
# sich das pro Umgebung setzen; Default passt zum lokalen docker-compose.

# --- Stufe 1: Build ---
FROM node:20-alpine AS build
WORKDIR /app

ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=$VITE_API_URL

# Erst nur die Manifeste kopieren → npm-Layer wird gecacht, solange sich die
# Abhängigkeiten nicht ändern.
COPY package.json ./
RUN npm install

COPY . .
RUN npm run build

# --- Stufe 2: Serve ---
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
