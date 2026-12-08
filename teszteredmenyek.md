# Teszteredmenyek - Docker Swarm Feladatkezelo

- Nyilvanos URL: https://ser-conscious-wiley-maine.trycloudflare.com
- Backend image: dulibalint/swarm-backend:1.0.1
- Frontend image: dulibalint/swarm-frontend:1.0.0
- Adatbazis image: postgres:16.6-alpine

## 1. Funkcionalis es kulso eleres
- Eredmeny: SIKERES (localhost:8080 es trycloudflare.com is betoltott, lathato a "Bajnokok ligaja meccsek megtekintese" tetel).

## 2. Skalazas (2 -> 3 -> 2)
- Eredmeny: SIKERES (docker service scale projekt_backend=3 -> 3/3 replika, majd visszaallitva 2-re).

## 3. Hibatures
- Eredmeny: SIKERES (backend kontener leallitasa utan a Swarm automatikusan ujrahasznalta/ujrainditotta a taskot).

## 4. Perzisztencia
- Eredmeny: SIKERES (projekt_database kontener torlese utan a Swarm ujrainditotta, az adatok megmaradtak).
