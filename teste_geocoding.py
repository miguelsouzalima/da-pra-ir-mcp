
import os
import json
import requests

from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import quote


# Carregar credenciais
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("GOOGLE_WEATHER_API_KEY")

if not API_KEY:
    raise SystemExit("Chave de API nao encontrada.")


# Endereco publico para teste
endereco = "Avenida Paulista, 1578, Sao Paulo, SP, Brasil"


# Codificar o endereco para a URL
endereco_codificado = quote(endereco, safe="")


# Endpoint da Geocoding API v4
url = (
    "https://geocode.googleapis.com/v4/geocode/address/"
    + endereco_codificado
)


headers = {
    "X-Goog-Api-Key": API_KEY
}


parametros = {
    "languageCode": "pt-BR",
    "regionCode": "BR"
}


try:

    resposta = requests.get(
        url,
        headers=headers,
        params=parametros,
        timeout=20
    )

    print("Status HTTP:", resposta.status_code)

    if resposta.status_code == 200:

        dados = resposta.json()
        resultados = dados.get("results", [])

        if not resultados:
            print("Nenhum endereco encontrado.")

        else:
            local = resultados[0]

            print("\nGoogle Geocoding API conectada!")
            print("Endereco:", local.get("formattedAddress"))
            print("Latitude:", local.get("location", {}).get("latitude"))
            print("Longitude:", local.get("location", {}).get("longitude"))
            print("Place ID:", local.get("placeId"))

            print("\nResposta original:")

            print(json.dumps(
                dados,
                indent=4,
                ensure_ascii=False
            ))

    else:
        print("Nao foi possivel localizar o endereco.")
        print("Verifique as permissoes e cotas da API.")

except requests.RequestException:
    print("Falha de comunicacao com a API.")

except ValueError:
    print("Resposta JSON invalida.")
