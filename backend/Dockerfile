# Backend-Image (FastAPI + Phase-1-Engine)
#
# WICHTIG: Der Build-Context ist die Repo-Wurzel (siehe docker-compose.yml),
# nicht der backend/-Ordner — nur so kommen wir an ../engine heran und können
# die Engine als Paket mitinstallieren.

FROM python:3.12-slim

WORKDIR /app

# 1) Engine zuerst installieren. Sie ändert sich selten, liegt also weit oben,
#    damit der Docker-Layer-Cache bei reinen Backend-Änderungen greift.
COPY engine/ /engine/
RUN pip install --no-cache-dir /engine

# 2) Backend-Abhängigkeiten. Ebenfalls vor dem App-Code kopiert, damit ein
#    Code-Edit nicht jedes Mal alle Pakete neu zieht.
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 3) App-Code zuletzt.
COPY backend/app/ /app/app/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
