import json

import requests


class BinanceAPI:
    #--------------------------------------------------#
    def __init__(self, interactive=True):
        # interactive=True  : usage console (print + question "save ?")
        # interactive=False : usage serveur (aucun print/input, voir server.py)
        self.BASE = "https://data-api.binance.vision"
        self.r = None
        self.interactive = interactive
    #--------------------------------------------------#
    def log(self, *args):
        if self.interactive:
            print(*args)
    #--------------------------------------------------#
    def pingBinance(self):                  # -1-
        self.r = requests.get(f"{self.BASE}/api/v3/ping", timeout=5) # timeout = seconds
        status = self.r.status_code
        self.log(status)
        self.askForSave(status)
        return status
    
    def get(self, path: str, **params):                  # -2-
        self.r = requests.get(f"{self.BASE}{path}", params=params, timeout=5)
        self.log(self.verifStatus(self.r.status_code)[1])
        
        data = self.r.json()
        self.log(data)
        
        self.askForSave(data)
        return data
    
    def getTokenPrice(self, tokens):                  # -3-
        lisOfTokens = tokens.split()
        if tokens == "" or len(lisOfTokens) == 0:
            return None
        if self.interactive:
            # verification token par token (message precis en console).
            # En mode serveur on s'en passe : la requete groupee ci-dessous
            # est refusee par Binance (4xx) si un token est invalide.
            for tokenTest in lisOfTokens:
                if requests.get(f"{self.BASE}/api/v3/ticker/price", params={"symbol":tokenTest}, timeout=5).status_code/100 == 4:
                    print("ERROR, token:", '"'+tokenTest+'"', "doesn't exist") # temporaire/Debug
                    return None
        self.log("List of tokens:", lisOfTokens)
        if len(lisOfTokens)==1:
            params = {"symbol":lisOfTokens[0]}
        elif len(lisOfTokens)>1:
            params = {"symbols": json.dumps(lisOfTokens, separators=(',', ':'))}
            
        self.r = requests.get(f"{self.BASE}/api/v3/ticker/price", params=params, timeout=5)
        self.log(self.verifStatus(self.r.status_code)[1])
        if self.r.status_code >= 400:   # token invalide (Binance repond 400)
            return None
            
        data = self.r.json()
        self.log(data)
        
        self.askForSave(data) 
        return data
    
    def getAllSymbols(self):                  # -4-
        self.r = requests.get(f"{self.BASE}/api/v3/exchangeInfo", timeout=5)
        self.log(self.verifStatus(self.r.status_code)[1])
        self.r.raise_for_status()
        
        data = self.r.json()["symbols"] # symbols[0] correspond aux symbols de la liste et non pas aux autres données liées à celle-ci
        symbols = ""
        for symbol in data:
            symbols += symbol["symbol"]+"\n"
        self.log(symbols)
        self.askForSave(symbols)      
        return data
    
    def getTopSymbols(self, limit=20): # Optionnel, en dehors du devoir     -5-
            # Fonction pas encore au maximum fini
            self.r = requests.get(f"{self.BASE}/api/v3/ticker/24hr", timeout=5)
            self.log(self.verifStatus(self.r.status_code)[1])
            self.r.raise_for_status()
            
            data = self.r.json()
            # Garder les paires en USDT
            symbols = [item for item in data 
                       if item["symbol"].endswith("USDT")]
            symbols.sort(key=lambda item: float(item["quoteVolume"]), reverse=True) # trier par volume echangé
            symbols = symbols[:limit] # récuperer les "limit" premières (20 par défaut)
            for item in symbols:
                self.log(item["symbol"], "Volume:", item["quoteVolume"])
            
            
            self.askForSave(symbols)      
            return symbols
    # -----------CHECK------------ #
    def verifStatus(self, status: int) -> tuple[bool, str]:
        if status != 404:
            status //= 100
            match status:
                case 1:
                    return (True, "information:"+str(status))
                case 2:
                    return (True, "request successful")
                case 3:
                    return (False, "redirection:"+str(status))
                case 4:
                    return (False, "ERROR client:"+str(status))
                case 5:
                    return (False, "ERROR server:"+str(status))
                case _:
                    return(False, "No responce code")
            
        else:
            return (False, "ERROR 404 not found")
    # ------------SAVE------------ #     (en dehors du devoir)
    def askForSave(self, item):
        if not self.interactive:
            return
        if input("Do you want save ? (to save -> yes) >>> ") == "yes":
            self.save(item)   
    def save(self, results):
        pass
# ----------------MENU---------------- #
def menu(bapi):
    while True:
        try:
            choices = ["ping", "get (anything)", "get token price", "get all symbols", "get top symbols"]
            text = "Choice an option:\n"
            for choice in range(len(choices)):
                text += str(choice+1)+"."+choices[choice]+"\n"
            print("--------------------")
            print(text)
            repInput = input("\n>>> ")
            repInput = int(repInput)
            if 1 <= repInput <= len(choices):
                break
            else:
                print("ERROR, Please choose a valid option")
                    
        except ValueError:
            print("ERROR, try again")
    match repInput:
        case 1:
            print(bapi.pingBinance())
        case 2:
            # ligne provisoir
            # bapi.get(input("PATH: "), .....) # recup un self.get(..., ....) deja ecrit dans un fichier local ou dans un server
            print('(!) le "get" (2)'+"n'est pas encore disponible, il n'est pas encore finit (!)")
        case 3:
            bapi.getTokenPrice(input("token: "))
        case 4:
            bapi.getAllSymbols()
        case 5:
            bapi.getTopSymbols()
# ------------------------------------- #
def main():
    bapi = BinanceAPI()
    run = True
    while run:
        menu(bapi)
        rep = input("Do you want continue ? (yes or enter | to continue) ")
        if rep != "yes" and rep != "":
            run = False


    # # -----------------FIN----------------- #
    print("--------------")
    input("fin\n>")


if __name__ == "__main__":   # le menu ne se lance plus a l'import (server.py importe ce fichier)
    main()
        
        
"""
HTTP STATUS CODE
"""
