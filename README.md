# Projet-API-Binance
Description:
-> Faire un programme d'entrainement pour apprendre à utiliser API avec un exemple concret. 
Notes et conseils:
-> Mettre un espace entre les symboles, lorsqu'on choisi l'option 3. (ex: BNBBTC BNBETH) et non : (BNBBTC/BNBETH ou BNBBTC;BNBETH)
-> L'option 2 n'est pas encore finit d'être développer elle est donc pour l'instant obsolète. 

## Backend HTTP (pour le front React)
Le fichier `server.py` expose le code de `main.py` en API HTTP (FastAPI) pour le front décrit dans le tutoriel "front React pour l'API Binance".

Lancement (le backend doit tourner sur le **port 8000**) :
```
pip install -r requirements.txt
uvicorn server:app --port 8000 --reload
```
Test des routes : http://localhost:8000/docs

| Route | Réponse |
|---|---|
| `GET /api/ping` | `{}` |
| `GET /api/prices?symbols=BTCUSDT,ETHUSDT` | `[{"symbol": "BTCUSDT", "price": "..."}]` (toujours une liste) ; 404 si un token est inconnu |
| `GET /api/symbols` | `["BTCUSDT", "ETHUSDT", ...]` |
| `GET /api/top-symbols?limit=20` | `[{"symbol": "BTCUSDT", "quoteVolume": "..."}]` |

Le menu console reste disponible : `python main.py`.
