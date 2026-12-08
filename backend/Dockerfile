# Alap Python környezet
FROM python:3.12.10-slim-bookworm

# Munkakönyvtár létrehozása
WORKDIR /app

# Szükséges csomagok bemásolása
COPY requirements.txt .

# Python csomagok telepítése
RUN pip install --no-cache-dir --default-timeout=180 --retries=10 -r requirements.txt

# Backend program bemásolása
COPY app.py .

# Az alkalmazás 5000-es portot használ
EXPOSE 5000

# A Backend elindítása
CMD ["python", "app.py"]