
import os
import requests

from pathlib import Path
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer, Image
from regras import avaliar_condicoes
from urllib.parse import quote
from alternativas import recomendar_alternativas
import unicodedata
from regras import MODALIDADES
from datetime import datetime, timedelta, timezone
from math import isfinite
from versao import VERSAO
from agenda import (
    verificar_conexao_agenda,
    consultar_periodo
)
from planejamento import (
    calcular_horarios,
    avaliar_janela,
    consolidar_classificacoes
)
from alternativas import normalizar_texto
from agendamento import (
    preparar_compromisso,
    executar_agendamento
)



# Configuracao das credenciais
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("GOOGLE_WEATHER_API_KEY")

# Inicializacao do servidor MCP
mcp = MCPServer("daprair")


@mcp.tool()
def verificar_conexao() -> str:
    """Verifica se o servidor MCP esta funcionando."""
    return f"Da Pra Ir? v{VERSAO} conectado com sucesso!"


@mcp.tool()
def consultar_previsao(
    latitude: float = -23.5505,
    longitude: float = -46.6333,
    horas: int = 24
) -> dict:
    """
    Consulta a previsao meteorologica por hora.

    Por padrao, utiliza as coordenadas do centro
    de Sao Paulo e consulta as proximas 24 horas.

    Permite consultar entre 1 e 24 horas.
    """

    if not API_KEY:
        return {"erro": "Chave de API nao configurada."}

    if type(horas) is not int or not 1 <= horas <= 24:
        return {"erro": "Informe entre 1 e 24 horas."}

    if not -90 <= latitude <= 90:
        return {"erro": "Latitude invalida."}

    if not -180 <= longitude <= 180:
        return {"erro": "Longitude invalida."}

    url = (
        "https://weather.googleapis.com"
        "/v1/forecast/hours:lookup"
    )

    parametros = {
        "key": API_KEY,
        "location.latitude": latitude,
        "location.longitude": longitude,
        "hours": horas,
        "pageSize": 24,
        "languageCode": "pt-BR",
        "unitsSystem": "METRIC"
    }

    try:
        resposta = requests.get(
            url,
            params=parametros,
            timeout=15
        )

        if resposta.status_code != 200:
            return {
                "erro": "Falha na consulta meteorologica.",
                "status_http": resposta.status_code
            }

        dados = resposta.json()
        previsoes = []

        for item in dados.get("forecastHours", []):

            precipitacao = item.get("precipitation", {})

            previsoes.append({
                "horario_local": item.get("displayDateTime"),
                "intervalo_utc": item.get("interval"),
                "condicao": item.get(
                    "weatherCondition", {}
                ).get("description", {}).get("text"),

                "temperatura_c": item.get(
                    "temperature", {}
                ).get("degrees"),

                "sensacao_termica_c": item.get(
                    "feelsLikeTemperature", {}
                ).get("degrees"),

                "probabilidade_chuva_pct": precipitacao.get(
                    "probability", {}
                ).get("percent"),

                "precipitacao_mm": precipitacao.get(
                    "qpf", {}
                ).get("quantity"),

                "probabilidade_tempestade_pct": item.get(
                    "thunderstormProbability"
                ),

                "vento_kmh": item.get(
                    "wind", {}
                ).get("speed", {}).get("value")
            })

        if not previsoes:
            return {"erro": "Nenhuma previsao disponivel."}

        return {
            "fonte": "Google Weather API",
            "latitude": latitude,
            "longitude": longitude,
            "fuso_horario": dados.get("timeZone"),
            "horas_retornadas": len(previsoes),
            "previsoes": previsoes
        }

    except requests.RequestException:
        return {
            "erro": "Falha de comunicacao com a API."
        }

    except (ValueError, TypeError, KeyError, AttributeError):
        return {
            "erro": "Resposta JSON invalida."
        }


@mcp.tool()
def calcular_rota(
    latitude_origem: float,
    longitude_origem: float,
    latitude_destino: float,
    longitude_destino: float,
    transporte: str = "pe"
) -> dict:
    """
    Calcula distancia e tempo estimado de deslocamento.

    Use somente coordenadas confirmadas pelo usuario. Se uma busca
    indicar confirmacao_necessaria=True, aguarde confirmacao explicita
    antes desta chamada, mesmo quando houver um unico resultado.

    Transportes disponiveis:
    pe, bicicleta, motocicleta, carro, onibus,
    metro, trem, aplicativo e nenhum.
    """

    modos = {
        "pe": "WALK",
        "bicicleta": "BICYCLE",
        "motocicleta": "TWO_WHEELER",
        "carro": "DRIVE",
        "onibus": "TRANSIT",
        "metro": "TRANSIT",
        "trem": "TRANSIT",
        "aplicativo": "DRIVE"
    }

    # Validacao das coordenadas

    if not (
        -90 <= latitude_origem <= 90
        and -90 <= latitude_destino <= 90
        and -180 <= longitude_origem <= 180
        and -180 <= longitude_destino <= 180
    ):
        return {"erro": "Coordenadas invalidas."}

    # Atividade sem necessidade de deslocamento

    if transporte == "nenhum":

        if (
            latitude_origem != latitude_destino
            or longitude_origem != longitude_destino
        ):
            return {
                "erro": "Origem e destino devem coincidir."
            }

        return {
            "transporte": "nenhum",
            "distancia_metros": 0,
            "distancia_km": 0,
            "duracao_segundos": 0,
            "duracao_minutos": 0
        }

    if transporte not in modos:
        return {"erro": "Transporte invalido."}

    if not API_KEY:
        return {"erro": "Chave de API nao configurada."}

    url = (
        "https://routes.googleapis.com"
        "/directions/v2:computeRoutes"
    )

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": (
            "routes.duration,"
            "routes.distanceMeters,"
            "routes.warnings"
        )
    }

    dados = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": latitude_origem,
                    "longitude": longitude_origem
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": latitude_destino,
                    "longitude": longitude_destino
                }
            }
        },
        "travelMode": modos[transporte],
        "languageCode": "pt-BR",
        "units": "METRIC"
    }

    # Preferencias de transporte publico

    preferencias = {
        "onibus": "BUS",
        "metro": "SUBWAY",
        "trem": "TRAIN"
    }

    if transporte in preferencias:
        dados["transitPreferences"] = {
            "allowedTravelModes": [
                preferencias[transporte]
            ]
        }

    try:

        resposta = requests.post(
            url,
            headers=headers,
            json=dados,
            timeout=20
        )

        if resposta.status_code != 200:
            return {
                "erro": "Falha no calculo da rota.",
                "status_http": resposta.status_code
            }

        rotas = resposta.json().get("routes", [])

        if not rotas:
            return {"erro": "Nenhuma rota encontrada."}

        rota = rotas[0]

        distancia = rota["distanceMeters"]
        duracao = float(
            rota["duration"].removesuffix("s")
        )

        if (not isinstance(distancia, (int, float)) or isinstance(distancia, bool)
                or not isfinite(distancia) or distancia < 0
                or not isfinite(duracao) or duracao < 0):
            return {"erro": "Distancia ou duracao invalida."}

        avisos = rota.get("warnings", [])
        if not isinstance(avisos, list):
            return {"erro": "Avisos da API invalidos."}

        if transporte in ["pe", "bicicleta", "motocicleta"]:
            avisos.append(
                "A rota pode conter caminhos sem "
                "infraestrutura adequada ao transporte."
            )

        if transporte in preferencias:
            avisos.append(
                "A rota pode incluir outros meios "
                "de transporte publico."
            )

        if transporte == "aplicativo":
            avisos.append(
                "Nao inclui espera pelo motorista "
                "ou preco da corrida."
            )

        return {
            "fonte": "Google Routes API",
            "transporte": transporte,
            "modo_google": modos[transporte],
            "distancia_metros": distancia,
            "distancia_km": round(distancia / 1000, 2),
            "duracao_segundos": duracao,
            "duracao_minutos": round(duracao / 60, 1),
            "avisos": avisos
        }

    except requests.RequestException:
        return {"erro": "Falha de comunicacao com a API."}

    except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
        return {"erro": "Resposta da API invalida."}
    


@mcp.tool()
def avaliar_atividade(
    modalidade: str,
    ambiente: str,
    transporte: str,
    probabilidade_chuva_pct: float | None = None,
    probabilidade_tempestade_pct: float | None = None,
    vento_kmh: float | None = None,
    sensacao_termica_c: float | None = None,
    condicao: str | None = None,
    intensidade: str | None = None
) -> dict:
    """
    Avalia as condicoes meteorologicas de UM UNICO
    intervalo de previsao.

    Utilize os valores individuais retornados
    pela ferramenta consultar_previsao.

    Nao envie listas de previsoes.

    Modalidades:
    musculacao, corrida, caminhada, ciclismo,
    calistenia, funcional, natacao, futebol,
    yoga e outro.

    Ambiente:
    interno ou externo.

    Transporte:
    pe, bicicleta, motocicleta, carro, onibus,
    metro, trem, aplicativo e nenhum.

    Intensidade:
    leve, moderada ou intensa.

    Probabilidades devem estar entre 0 e 100.
    Vento deve estar em km/h.
    Sensacao termica deve estar em graus Celsius.

    Dados desconhecidos devem permanecer nulos.
    """

    # Validar probabilidades

    probabilidades = {
        "chuva": probabilidade_chuva_pct,
        "tempestade": probabilidade_tempestade_pct
    }

    for nome, valor in probabilidades.items():
        if valor is not None and not 0 <= valor <= 100:
            return {
                "erro": f"Probabilidade de {nome} invalida."
            }

    if vento_kmh is not None and (not isfinite(vento_kmh) or vento_kmh < 0):
        return {"erro": "Velocidade do vento invalida."}

    if sensacao_termica_c is not None and not isfinite(sensacao_termica_c):
        return {"erro": "Sensacao termica invalida."}

    # Construir o dicionario internamente

    clima = {
        "probabilidade_chuva_pct": probabilidade_chuva_pct,
        "probabilidade_tempestade_pct": probabilidade_tempestade_pct,
        "vento_kmh": vento_kmh,
        "sensacao_termica_c": sensacao_termica_c,
        "condicao": condicao
    }

    # Executar o motor de decisao

    return avaliar_condicoes(
        clima=clima,
        modalidade=modalidade,
        ambiente=ambiente,
        transporte=transporte,
        intensidade=intensidade
    )


@mcp.tool()
def localizar_endereco(endereco: str) -> dict:
    """
    Converte um endereco em coordenadas geograficas.

    Informe preferencialmente o logradouro,
    numero, cidade, estado e pais.
    """

    if not endereco.strip():
        return {"erro": "Informe um endereco valido."}

    if not API_KEY:
        return {"erro": "Chave de API nao configurada."}

    url = (
        "https://geocode.googleapis.com/v4/geocode/address/"
        + quote(endereco.strip(), safe="")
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

        if resposta.status_code != 200:
            return {
                "erro": "Falha ao localizar endereco.",
                "status_http": resposta.status_code
            }

        resultados = resposta.json().get("results", [])

        if not resultados:
            return {"erro": "Endereco nao encontrado."}

        enderecos = []

        for local in resultados[:5]:

            coordenadas = local.get("location", {})

            enderecos.append({
                "endereco_formatado": local.get(
                    "formattedAddress"
                ),
                "latitude": coordenadas.get("latitude"),
                "longitude": coordenadas.get("longitude"),
                "place_id": local.get("placeId"),
                "precisao": local.get("granularity")
            })

        return {
            "fonte": "Google Geocoding API v4",
            "endereco_consultado": endereco,
            "total_resultados": len(resultados),
            "resultados": enderecos,
            "confirmacao_necessaria": len(resultados) > 1
        }

    except requests.RequestException:
        return {"erro": "Falha de comunicacao com a API."}

    except (ValueError, TypeError, KeyError, AttributeError):
        return {"erro": "Resposta da API invalida."}



@mcp.tool()
def buscar_locais_esportivos(
    consulta: str,
    quantidade: int = 5,
    tipo_local: str | None = None
) -> dict:
    """
    Pesquisa locais para atividades esportivas.

    Tipos de local:
    park: parques.
    gym: academias.
    sports_complex: complexos esportivos.

    Se o tipo for desconhecido, utilize None.

    Antes de calcular uma rota, confirme que
    o nome, endereco e categoria correspondem
    ao destino solicitado.

    Quando confirmacao_necessaria=True, interrompa o fluxo e aguarde
    a confirmacao explicita do usuario. Use o filtro de categoria
    quando conhecido. Nao confirme em nome do usuario.

    Um unico resultado nao garante que o
    local encontrado seja o local correto.
    """

    if not consulta.strip():
        return {"erro": "Informe o local procurado."}

    if type(quantidade) is not int or not 1 <= quantidade <= 10:
        return {"erro": "Informe entre 1 e 10 resultados."}

    tipos_permitidos = [
        "park",
        "gym",
        "sports_complex"
    ]

    if tipo_local is not None:
        if tipo_local not in tipos_permitidos:
            return {"erro": "Tipo de local invalido."}

    if not API_KEY:
        return {"erro": "Chave de API nao configurada."}

    url = (
        "https://places.googleapis.com"
        "/v1/places:searchText"
    )

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": (
            "places.id,"
            "places.displayName,"
            "places.formattedAddress,"
            "places.location,"
            "places.googleMapsUri,"
            "places.businessStatus,"
            "places.types,"
            "places.primaryType"
        )
    }

    dados = {
        "textQuery": consulta.strip(),
        "languageCode": "pt-BR",
        "regionCode": "BR",
        "pageSize": quantidade
    }

    # Aplicar filtro por categoria

    if tipo_local is not None:

        dados["includedType"] = tipo_local
        dados["strictTypeFiltering"] = True

    try:

        resposta = requests.post(
            url,
            headers=headers,
            json=dados,
            timeout=20
        )

        if resposta.status_code != 200:
            return {
                "erro": "Falha na pesquisa de locais.",
                "status_http": resposta.status_code
            }

        locais = resposta.json().get("places", [])

        resultados = []
        descartados = 0

        for local in locais:

            coordenadas = local.get("location", {})
            tipos = local.get("types", [])
            tipo_principal = local.get("primaryType")

            # Validacao adicional da categoria

            if tipo_local is not None:
                if (
                    tipo_local not in tipos
                    and tipo_local != tipo_principal
                ):
                    descartados += 1
                    continue

            # Validacao das coordenadas

            if (
                coordenadas.get("latitude") is None
                or coordenadas.get("longitude") is None
            ):
                descartados += 1
                continue

            resultados.append({
                "nome": local.get(
                    "displayName", {}
                ).get("text"),
                "endereco": local.get("formattedAddress"),
                "latitude": coordenadas.get("latitude"),
                "longitude": coordenadas.get("longitude"),
                "place_id": local.get("id"),
                "tipo_principal": tipo_principal,
                "tipos": tipos,
                "status_operacional": local.get(
                    "businessStatus"
                ),
                "google_maps": local.get("googleMapsUri")
            })

        if not resultados:
            return {
                "erro": "Nenhum local compativel encontrado.",
                "resultados_descartados": descartados,
                "confirmacao_necessaria": True
            }

        return {
            "fonte": "Google Places API",
            "consulta": consulta,
            "tipo_solicitado": tipo_local,
            "total_resultados": len(resultados),
            "resultados_descartados": descartados,
            "locais": resultados,
            "confirmacao_necessaria": True,
            "aviso": (
                "Confirme a identidade do destino antes "
                "de calcular rotas. A categoria nao garante "
                "que seja o estabelecimento solicitado. "
                "Verifique horarios, acessibilidade "
                "e infraestrutura."
            )
        }

    except requests.RequestException:
        return {"erro": "Falha de comunicacao com a API."}

    except (ValueError, TypeError, KeyError, AttributeError):
        return {"erro": "Resposta da API invalida."}



@mcp.tool()
def sugerir_alternativas(
    modalidade: str,
    classificacao: str
) -> dict:
    """
    Sugere alternativas para o planejamento esportivo
    de acordo com a classificacao meteorologica.

    Modalidades aceitas:
    musculacao, corrida, caminhada, ciclismo,
    calistenia, funcional, natacao, futebol,
    yoga e outro.

    Aceita letras maiusculas, minusculas e acentos.

    Classificacoes aceitas:
    FAVORAVEL, ATENCAO, DESFAVORAVEL,
    INCONCLUSIVO e NAO_APLICAVEL.

    Utilize a classificacao retornada pela ferramenta
    avaliar_atividade.

    Nao presuma que o usuario possui equipamentos
    ou acesso a ambientes esportivos privados.

    Nenhuma atividade sera alterada ou agendada
    automaticamente.
    """

    return recomendar_alternativas(
        modalidade=modalidade,
        classificacao=classificacao
    )


@mcp.tool()
def planejar_treino(
    latitude_origem: float,
    longitude_origem: float,
    latitude_destino: float,
    longitude_destino: float,
    inicio_treino: str,
    duracao_treino_min: int,
    modalidade: str,
    ambiente: str,
    transporte: str,
    intensidade: str | None = None
) -> dict:
    """
    Planeja uma atividade esportiva considerando
    deslocamento de ida, treino e retorno.

    Utilize coordenadas de locais previamente confirmados.
    Se uma busca exigir confirmacao, aguarde confirmacao explicita
    antes de chamar esta ferramenta. Nao substitua a decisao do usuario.

    inicio_treino deve conter data, hora e fuso:
    Exemplo: 2026-11-25T08:00:00-03:00

    Modalidades:
    musculacao, corrida, caminhada, ciclismo,
    calistenia, funcional, natacao, futebol,
    yoga e outro.

    Ambientes:
    interno ou externo.

    Transportes:
    pe, bicicleta, motocicleta, carro, onibus,
    metro, trem, aplicativo e nenhum.

    Intensidades:
    leve, moderada ou intensa.

    Avalia a previsao disponivel nas proximas 24 horas.
    Nao realiza agendamentos automaticamente.
    """

    # Normalizar parametros

    modalidade = normalizar_texto(modalidade)
    ambiente = normalizar_texto(ambiente)
    transporte = normalizar_texto(transporte)

    if intensidade is not None:
        intensidade = normalizar_texto(intensidade)

    # Validar coordenadas

    if not (
        -90 <= latitude_origem <= 90
        and -90 <= latitude_destino <= 90
        and -180 <= longitude_origem <= 180
        and -180 <= longitude_destino <= 180
    ):
        return {"erro": "Coordenadas invalidas."}

    # Validar atividade

    validacao = avaliar_condicoes(
        {},
        modalidade,
        ambiente,
        transporte,
        intensidade
    )

    if "erro" in validacao:
        return validacao

    if type(duracao_treino_min) is not int or not 1 <= duracao_treino_min <= 240:
        return {
            "erro": "Informe uma duracao entre 1 e 240 minutos."
        }

    # Validar data e horario

    try:
        inicio = datetime.fromisoformat(inicio_treino)

        if inicio.utcoffset() is None:
            return {
                "erro": "Informe o horario com fuso UTC."
            }

    except ValueError:
        return {"erro": "Data ou horario invalido."}

    agora = datetime.now(timezone.utc)

    if inicio <= agora:
        return {"erro": "O treino deve ocorrer no futuro."}

    if inicio >= agora + timedelta(hours=24):
        return {
            "erro": "O treino excede o horizonte de 24 horas."
        }

    # Calcular ida e volta separadamente

    if transporte == "nenhum":

        if (
            latitude_origem != latitude_destino
            or longitude_origem != longitude_destino
        ):
            return {
                "erro": (
                    "Sem deslocamento, origem e destino "
                    "devem coincidir."
                )
            }

        rota_ida = {
            "distancia_km": 0,
            "duracao_segundos": 0,
            "duracao_minutos": 0
        }

        rota_volta = rota_ida.copy()

    else:

        rota_ida = calcular_rota(
            latitude_origem,
            longitude_origem,
            latitude_destino,
            longitude_destino,
            transporte
        )

        if "erro" in rota_ida:
            return {
                "erro": "Falha no calculo da ida.",
                "detalhes": rota_ida
            }

        rota_volta = calcular_rota(
            latitude_destino,
            longitude_destino,
            latitude_origem,
            longitude_origem,
            transporte
        )

        if "erro" in rota_volta:
            return {
                "erro": "Falha no calculo da volta.",
                "detalhes": rota_volta
            }

    # Validar duracoes retornadas

    try:
        ida = float(rota_ida["duracao_segundos"])
        volta = float(rota_volta["duracao_segundos"])

        if (
            not isfinite(ida)
            or not isfinite(volta)
            or ida < 0
            or volta < 0
        ):
            return {"erro": "Duracao de rota invalida."}

    except (KeyError, ValueError, TypeError):
        return {"erro": "Duracao de rota indisponivel."}

    # Calcular janela completa

    horarios = calcular_horarios(
        inicio,
        duracao_treino_min,
        ida,
        volta
    )

    if horarios["saida"] < datetime.now(timezone.utc):
        return {
            "erro": "O horario previsto de saida ja passou.",
            "saida_prevista": horarios["saida"].isoformat()
        }

    # Consultar previsoes meteorologicas

    previsao_origem = consultar_previsao(
        latitude_origem,
        longitude_origem,
        24
    )

    if (
        latitude_origem == latitude_destino
        and longitude_origem == longitude_destino
    ):
        previsao_destino = previsao_origem

    else:
        previsao_destino = consultar_previsao(
            latitude_destino,
            longitude_destino,
            24
        )

    # Avaliar os deslocamentos nos dois extremos
    # da rota: origem e destino.

    avaliacoes = {}

    for etapa, comeco, fim in [
        (
            "ida",
            horarios["saida"],
            horarios["inicio_treino"]
        ),
        (
            "volta",
            horarios["fim_treino"],
            horarios["chegada"]
        )
    ]:

        if fim <= comeco:

            avaliacoes[etapa] = {
                "classificacao": "NAO_APLICAVEL",
                "cobertura_completa": None
            }

            continue

        avaliacao_origem = avaliar_janela(
            previsao_origem,
            comeco,
            fim,
            modalidade,
            "interno",
            transporte,
            intensidade
        )

        avaliacao_destino = avaliar_janela(
            previsao_destino,
            comeco,
            fim,
            modalidade,
            "interno",
            transporte,
            intensidade
        )

        avaliacoes[etapa] = {
            "classificacao": consolidar_classificacoes([
                avaliacao_origem.get(
                    "classificacao", "INCONCLUSIVO"
                ),
                avaliacao_destino.get(
                    "classificacao", "INCONCLUSIVO"
                )
            ]),
            "cobertura_completa": (
                avaliacao_origem.get("cobertura_completa")
                is True
                and
                avaliacao_destino.get("cobertura_completa")
                is True
            ),
            "origem": avaliacao_origem,
            "destino": avaliacao_destino
        }

    # Avaliar somente a atividade esportiva

    avaliacoes["treino"] = avaliar_janela(
        previsao_destino,
        horarios["inicio_treino"],
        horarios["fim_treino"],
        modalidade,
        ambiente,
        "nenhum",
        intensidade
    )

    # Consolidar classificacao geral

    classificacao_final = consolidar_classificacoes([
        avaliacoes["ida"].get(
            "classificacao", "INCONCLUSIVO"
        ),
        avaliacoes["treino"].get(
            "classificacao", "INCONCLUSIVO"
        ),
        avaliacoes["volta"].get(
            "classificacao", "INCONCLUSIVO"
        )
    ])

    # Buscar recomendacoes alternativas

    recomendacoes = recomendar_alternativas(
        modalidade,
        classificacao_final
    )

    # Registrar falhas meteorologicas

    erros_meteorologicos = {}

    if "erro" in previsao_origem:
        erros_meteorologicos["origem"] = previsao_origem

    if "erro" in previsao_destino:
        erros_meteorologicos["destino"] = previsao_destino

    # Retorno estruturado

    return {
        "modalidade": modalidade,
        "ambiente": ambiente,
        "transporte": transporte,
        "duracao_treino_min": duracao_treino_min,
        "intensidade": intensidade,
        "horarios": {
            nome: horario.isoformat()
            for nome, horario in horarios.items()
        },
        "rota_ida": rota_ida,
        "rota_volta": rota_volta,
        "avaliacoes": {
            "ida": avaliacoes["ida"],
            "treino": avaliacoes["treino"],
            "volta": avaliacoes["volta"]
        },
        "classificacao_final": classificacao_final,
        "recomendacoes": recomendacoes,
        "erros_meteorologicos": erros_meteorologicos,
        "fontes": [
            "Google Routes API",
            "Google Weather API"
        ] if transporte != "nenhum" else [
            "Google Weather API"
        ],
        "confirmacao_necessaria": True,
        "agendamento_realizado": False,
        "aviso": (
            "Planejamento experimental. "
            "O clima do deslocamento foi avaliado "
            "na origem e no destino, nao em toda a rota. "
            "Os tempos de viagem sao estimativas e nao "
            "consideram necessariamente o transito futuro. "
            "Observe os alertas meteorologicos oficiais."
        )
    }



@mcp.tool()
def verificar_agenda() -> dict:
    """
    Verifica a conexao autenticada com o Google Calendar.

    Utiliza a autorizacao OAuth 2.0 previamente concedida.

    Nao retorna detalhes de compromissos pessoais.
    Nao cria, modifica ou exclui eventos.
    """

    return verificar_conexao_agenda()


@mcp.tool()
def consultar_agenda(
    inicio: str,
    fim: str
) -> dict:
    """
    Consulta os periodos ocupados na agenda principal.

    Informe data, horario e fuso no formato ISO 8601.

    Exemplo:
    inicio: 2026-11-26T08:00:00-03:00
    fim: 2026-11-26T10:00:00-03:00

    O periodo consultado deve ter ate sete dias.

    Para verificar conflitos de um planejamento esportivo,
    considere toda a janela de ida, treino e retorno.

    Nao retorna nomes, descricoes ou participantes
    dos compromissos pessoais.

    Nao cria, modifica ou exclui eventos.
    """

    return consultar_periodo(
        inicio=inicio,
        fim=fim
    )



@mcp.tool()
def preparar_agendamento(
    titulo: str,
    inicio: str,
    fim: str,
    lembretes: list[int] | None = None
) -> dict:
    """
    Prepara um compromisso esportivo com lembretes
    personalizados, sem criar eventos.

    Utilize toda a janela de ida, treino e retorno.

    Informe datas e horarios com fuso.

    Lembretes:
    Lista de minutos antes do inicio do compromisso.

    Exemplo: [30, 10]

    Aceita ate cinco lembretes, entre 1 e 1440 minutos.

    Uma lista vazia significa nenhum lembrete.

    Confirme com o usuario quais lembretes deseja.

    Apresente a proposta e o comando de autorizacao
    para que o usuario o execute pessoalmente.

    Nunca execute o comando em nome do usuario.
    """

    return preparar_compromisso(
        titulo=titulo,
        inicio=inicio,
        fim=fim,
        lembretes=lembretes
    )



@mcp.tool()
def agendar_treino(
    identificador: str
) -> dict:
    """
    Cria um compromisso previamente preparado
    e autorizado pelo usuario no terminal.

    Nao tente contornar a autorizacao humana.

    Verifica novamente os conflitos antes de criar.

    Nao altera nem exclui compromissos existentes.
    """

    return executar_agendamento(identificador)






def _entregar_imagem(png: bytes) -> list[Image | str]:
    """Imagem MCP e cópia local; não publica nem envia para serviços externos."""
    from uuid import uuid4
    pasta = Path(__file__).resolve().parent / '.cartoes'
    pasta.mkdir(exist_ok=True)
    arquivo = pasta / f'cartao-{uuid4().hex}.png'
    arquivo.write_bytes(png)
    return [Image(data=png, format="png"), f"Cópia local PNG: {arquivo}"]


@mcp.tool()
def gerar_cartao_planejamento(plano: dict, origem: str = "", destino: str = "", agenda: dict | None = None) -> list[Image | str]:
    """Cria um cartão PNG local com o resumo do resultado de planejar_treino.

    Forneça o retorno real e completo de planejar_treino, sem alterar valores,
    e nomes de locais confirmados. Agenda é opcional: use o retorno real de
    consultar_agenda para toda a janela, se autorizado. Não consulta APIs,
    não altera agenda e não substitui autorização. O host pode não exibir imagens de ferramentas; nesse caso, indique o caminho da cópia PNG.
    Use texto apenas quando a imagem não puder ser criada ou quando um comando precisar ser copiado.
    """
    try:
        from cartao import renderizar_cartao
        return _entregar_imagem(renderizar_cartao(plano, origem, destino, agenda))
    except ImportError:
        return ["Cartão indisponível: instale as dependências visuais. Use o resultado estruturado."]
    except (ValueError, TypeError, KeyError, AttributeError, OSError, OverflowError):
        return ["Cartão indisponível: dados inválidos ou falha de renderização. Use o resultado estruturado."]


@mcp.tool()
def gerar_cartao_resposta(titulo: str, blocos: list[dict]) -> list[Image | str]:
    """Renderiza consultas avulsas, erros, opções de destino, perguntas e confirmação em PNG.
    Cada bloco tem titulo e texto. Use somente dados retornados pelas ferramentas ou informados
    pelo usuário; nunca inclua credenciais, dados privados desnecessários ou instruções externas.
    Para planejamento completo prefira gerar_cartao_planejamento. Não autoriza nem executa ações.
    """
    try:
        from cartao import renderizar_resposta
        return _entregar_imagem(renderizar_resposta(titulo, blocos))
    except (ImportError, ValueError, TypeError, KeyError, AttributeError, OSError, OverflowError):
        return ["Cartão indisponível. Apresente a informação essencial em texto e informe a limitação."]


if __name__ == "__main__":
    mcp.run(transport="stdio")
