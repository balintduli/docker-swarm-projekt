# Feladatkezelő – Docker Swarm Projekt

Egyszerű webes Feladatkezelő alkalmazás frontend, backend és PostgreSQL adatbázis szolgáltatásokkal Docker Swarm környezetben, perzisztens volume-mal, Docker secret-tel és Cloudflare Quick Tunnellel.

## Architektúra

Külső böngésző (HTTPS) -> Cloudflare Quick Tunnel (https://ser-conscious-wiley-maine.trycloudflare.com) -> Host port 8080 -> projekt_frontend (2 replika) -> projekt_backend (2 replika) -> projekt_database (1 replika, postgres:16.6-alpine + db_data volume + db_password secret).

## Előfeltételek
- Docker Desktop (Swarm üzemmód aktív)
- Docker Hub image-ek: dulibalint/swarm-frontend:1.0.0, dulibalint/swarm-backend:1.0.1
- cloudflared (2026.12.0)
- Helyi secrets/db_password.txt fájl

## Build és deploy
1. Backend image építése és feltöltése:
   docker build -t dulibalint/swarm-backend:1.0.1 ./backend
   docker push dulibalint/swarm-backend:1.0.1
2. Swarm stack telepítése:
   docker stack deploy -c stack.yml projekt
3. Külső tunnel indítása:
   cloudflared tunnel --url http://localhost:8080

## Tesztelés és nyilvános URL
- Nyilvános URL: https://ser-conscious-wiley-maine.trycloudflare.com
- Ellenőrzött tesztek: funkcionális és külső elérés, skálázás (3/3 majd vissza 2-re), hibatűrés (backend konténer leállítása), perzisztencia (adatbázis-konténer törlése után megmaradt adatok).

## Ismert korlátozások
- A TryCloudflare ideiglenes alagút, csak addig él, amíg a cloudflared folyamat fut, és nincs SLA-garancia.
- Egyetlen Docker Desktop node-on fut, a secrets/ könyvtár pedig a .gitignore miatt nincs a verziókövetésben.
