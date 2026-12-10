"""Backend HTTP (FastAPI) pour le front React "Binance Explorer".

Lancement :  uvicorn server:app --port 8000 --reload
Docs / tests des routes :  http://localhost:8000/docs

Routes (contrat d'API du tutoriel front) :
    GET /api/ping                              -> {}
    GET /api/prices?symbols=BTCUSDT,ETHUSDT    -> [{"symbol": "...", "price": "..."}]
    GET /api/symbols                           -> ["BTCUSDT", "ETHUSDT", ...]
    GET /api/top-symbols?limit=20              -> [{"symbol": "...", "quoteVolume": "..."}]
"""
import re

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from main import BinanceAPI

app = FastAPI(title="Binance API")

# Le front utilise le proxy Vite (/api -> :8000), donc le CORS n'est pas necessaire
# en developpement. On l'autorise quand meme pour un appel direct depuis Vite.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def new_binance() -> BinanceAPI:
    # Une instance par requete : BinanceAPI garde la derniere reponse dans self.r,
    # ce qui n'est pas sur si plusieurs requetes arrivent en meme temps.
    return BinanceAPI(interactive=False)


def binance_unreachable(err: Exception) -> HTTPException:
    return HTTPException(status_code=502, detail=f"Binance injoignable ou en erreur : {err}")


@app.get("/api/ping")
def ping():
    try:
        status = new_binance().pingBinance()
    except requests.RequestException as err:
        raise binance_unreachable(err)
    if status != 200:
        raise HTTPException(status_code=502, detail=f"Binance a repondu {status}")
    return {}


@app.get("/api/prices")
def prices(symbols: str = Query(..., description="Tokens separes par des virgules, ex: BTCUSDT,ETHUSDT")):
    # le front envoie "BTCUSDT,ETHUSDT" ; on accepte aussi espaces et points-virgules
    tokens = [s.upper() for s in re.split(r"[\s,;]+", symbols) if s]
    if not tokens:
        raise HTTPException(status_code=400, detail="Aucun token fourni")
    try:
        data = new_binance().getTokenPrice(" ".join(tokens))
    except requests.RequestException as err:
        raise binance_unreachable(err)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Token inconnu parmi : {', '.join(tokens)}")
    # Binance renvoie un objet pour un seul token : le contrat veut toujours une liste
    return data if isinstance(data, list) else [data]


@app.get("/api/symbols")
def symbols():
    try:
        data = new_binance().getAllSymbols()
    except requests.RequestException as err:
        raise binance_unreachable(err)
    return [item["symbol"] for item in data]


@app.get("/api/top-symbols")
def top_symbols(limit: int = Query(20, ge=1, le=100)):
    try:
        data = new_binance().getTopSymbols(limit)
    except requests.RequestException as err:
        raise binance_unreachable(err)
    return [{"symbol": item["symbol"], "quoteVolume": item["quoteVolume"]} for item in data]
