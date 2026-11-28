
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


# Carregar credenciais
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("GOOGLE_WEATHER_API_KEY")

if not API_KEY:
    raise SystemExit("Chave de API nao encontrada.")


# Endpoint da Google Places API
url = "https://places.googleapis.com/v1/places:searchText"


# Cabecalhos da requisicao
headers = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": API_KEY,
    "X-Goog-FieldMask": (
        "places.id,"
        "places.displayName,"
        "places.formattedAddress,"
        "places.location,"
        "places.googleMapsUri,"
        "places.businessStatus"
    )
}


# Parametros da pesquisa
dados = {
    "textQuery": "Parques para corrida em Sao Paulo, SP",
    "languageCode": "pt-BR",
    "regionCode": "BR",
    "pageSize": 5
}


try:

    resposta = requests.post(
        url,
        headers=headers,
        json=dados,
        timeout=20
    )

    print("Status HTTP:", resposta.status_code)

    if resposta.status_code == 200:

        locais = resposta.json().get("places", [])

        print("\nGoogle Places API conectada!")
        print("Locais encontrados:", len(locais))

        for numero, local in enumerate(locais, start=1):

            nome = local.get("displayName", {}).get("text")
            coordenadas = local.get("location", {})

            print("\n" + "=" * 45)
            print("Local:", numero)
            print("Nome:", nome)
            print("Endereco:", local.get("formattedAddress"))
            print("Latitude:", coordenadas.get("latitude"))
            print("Longitude:", coordenadas.get("longitude"))
            print("Place ID:", local.get("id"))
            print("Status:", local.get("businessStatus"))
            print("Google Maps:", local.get("googleMapsUri"))

    else:
        print("Nao foi possivel buscar os locais.")
        print("Verifique as permissoes e cotas da API.")

except requests.RequestException:
    print("Falha de comunicacao com a API.")

except ValueError:
    print("Resposta JSON invalida.")
