
import os
import json
import requests

from pathlib import Path
from dotenv import load_dotenv


# Carregar credenciais
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("GOOGLE_WEATHER_API_KEY")

if not API_KEY:
    raise SystemExit("Chave de API nao encontrada.")


# Endpoint da Google Routes API
url = "https://routes.googleapis.com/directions/v2:computeRoutes"


# Cabecalhos da requisicao
headers = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": API_KEY,
    "X-Goog-FieldMask": (
        "routes.duration,"
        "routes.distanceMeters"
    )
}


# Configuracao do trajeto
dados = {
    "origin": {
        "location": {
            "latLng": {
                "latitude": -23.5505,
                "longitude": -46.6333
            }
        }
    },
    "destination": {
        "location": {
            "latLng": {
                "latitude": -23.5614,
                "longitude": -46.6559
            }
        }
    },
    "travelMode": "WALK",
    "languageCode": "pt-BR",
    "units": "METRIC"
}


# Realizar a consulta
try:
    resposta = requests.post(
        url,
        headers=headers,
        json=dados,
        timeout=20
    )

    print("Status HTTP:", resposta.status_code)

    if resposta.status_code == 200:

        resultado = resposta.json()
        rotas = resultado.get("routes", [])

        if not rotas:
            print("Nenhuma rota encontrada.")

        else:
            rota = rotas[0]

            distancia = rota["distanceMeters"]
            duracao = float(
                rota["duration"].removesuffix("s")
            )

            print("\nGoogle Routes API conectada!")
            print("Transporte:", dados["travelMode"])
            print(f"Distancia: {distancia / 1000:.2f} km")
            print(f"Duracao: {duracao / 60:.1f} minutos")

            print("\nResposta original:")

            print(json.dumps(
                resultado,
                indent=4,
                ensure_ascii=False
            ))

    else:
        print("Nao foi possivel calcular a rota.")
        print("Verifique as permissoes e cotas da API.")

except requests.RequestException:
    print("Falha de comunicacao com a API.")

except (ValueError, KeyError):
    print("Resposta da API invalida ou incompleta.")
