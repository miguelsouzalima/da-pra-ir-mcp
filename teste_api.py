
import os
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

# Carregar a chave de API
load_dotenv(Path(__file__).with_name(".env"))

api_key = os.getenv("GOOGLE_WEATHER_API_KEY")

if not api_key:
    raise SystemExit("Chave de API nao encontrada.")

# Endpoint da Google Weather API
url = "https://weather.googleapis.com/v1/forecast/hours:lookup"

# Parametros da consulta
parametros = {
    "key": api_key,
    "location.latitude": -23.5505,
    "location.longitude": -46.6333,
    "hours": 3,
    "languageCode": "pt-BR",
    "unitsSystem": "METRIC"
}

# Realizar a requisicao
try:
    resposta = requests.get(
        url,
        params=parametros,
        timeout=15
    )

    print("Status HTTP:", resposta.status_code)

    if resposta.status_code == 200:
        print("Google Weather API conectada com sucesso!")

        dados = resposta.json()

        print(json.dumps(
            dados,
            indent=4,
            ensure_ascii=False
        ))

    else:
        print("Erro ao consultar a API.")

except requests.RequestException:
    print("Falha de comunicacao com a API.")
