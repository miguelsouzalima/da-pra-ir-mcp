from math import isfinite

# Catalogo de modalidades esportivas

MODALIDADES = {
    "musculacao": "moderada",
    "corrida": "intensa",
    "caminhada": "moderada",
    "ciclismo": "intensa",
    "calistenia": "intensa",
    "funcional": "intensa",
    "natacao": "intensa",
    "futebol": "intensa",
    "yoga": "leve",
    "outro": "moderada"
}


# Exposicao por meio de transporte

TRANSPORTES = {
    "pe": "alta",
    "bicicleta": "alta",
    "motocicleta": "alta",
    "carro": "reduzida",
    "onibus": "parcial",
    "metro": "parcial",
    "trem": "parcial",
    "aplicativo": "reduzida",
    "nenhum": "nenhuma"
}


def avaliar_condicoes(
    clima: dict,
    modalidade: str,
    ambiente: str,
    transporte: str,
    intensidade: str | None = None
) -> dict:

    """Avalia um intervalo meteorologico."""

    if modalidade not in MODALIDADES:
        return {"erro": "Modalidade invalida."}

    if transporte not in TRANSPORTES:
        return {"erro": "Transporte invalido."}

    if ambiente not in ["interno", "externo"]:
        return {"erro": "Ambiente invalido."}

    intensidade = intensidade or MODALIDADES[modalidade]

    if intensidade not in ["leve", "moderada", "intensa"]:
        return {"erro": "Intensidade invalida."}

    exposicao = TRANSPORTES[transporte]

    if ambiente == "externo":
        exposicao = "alta"

    motivos = []
    ausentes = []
    nivel = 0

    # Atividade interna sem deslocamento

    if exposicao == "nenhuma":
        return {
            "modalidade": modalidade,
            "ambiente": ambiente,
            "transporte": transporte,
            "intensidade": intensidade,
            "exposicao": exposicao,
            "classificacao": "NAO_APLICAVEL",
            "motivos": [
                "Treino interno sem deslocamento.",
                "Condicoes internas nao avaliadas."
            ],
            "dados_ausentes": [],
            "aviso": (
                "A avaliacao meteorologica externa "
                "nao se aplica a este cenario."
            )
        }

    # Extracao dos dados meteorologicos

    chuva = clima.get("probabilidade_chuva_pct")
    tempestade = clima.get("probabilidade_tempestade_pct")
    vento = clima.get("vento_kmh")
    sensacao = clima.get("sensacao_termica_c")
    condicao = str(clima.get("condicao") or "").lower()

    # Valores meteorologicos malformados nao podem produzir falsa seguranca.
    for nome, valor in (("chuva", chuva), ("tempestade", tempestade),
                        ("vento", vento), ("sensacao_termica", sensacao)):
        if valor is None:
            continue
        if (not isinstance(valor, (int, float)) or isinstance(valor, bool)
                or not isfinite(valor)
                or (nome in ("chuva", "tempestade") and not 0 <= valor <= 100)
                or (nome == "vento" and valor < 0)):
            return {"erro": f"Dado meteorologico invalido: {nome}",
                    "classificacao": "INCONCLUSIVO"}

    # Verificacao de dados essenciais

    dados = {
        "chuva": chuva,
        "tempestade": tempestade,
        "vento": vento,
        "sensacao_termica": sensacao
    }

    for nome, valor in dados.items():
        if valor is None:
            ausentes.append(nome)

    # Regra de tempestade

    if "tempestade" in condicao or "trovoada" in condicao:
        nivel = 2
        motivos.append("Previsao de tempestade.")

    if tempestade is not None:

        if tempestade >= 30:
            nivel = 2
            motivos.append(
                "Probabilidade elevada de tempestade."
            )

        elif tempestade >= 10:
            nivel = max(nivel, 1)
            motivos.append(
                "Possibilidade de tempestade."
            )

    # Regra de chuva

    if chuva is not None:

        if chuva >= 60 and exposicao == "alta":
            nivel = 2
            motivos.append(
                "Alta probabilidade de chuva e exposicao."
            )

        elif chuva >= 30:
            nivel = max(nivel, 1)
            motivos.append(
                "Possibilidade de chuva no periodo."
            )

    # Regra de vento

    if vento is not None:

        if vento >= 40 and exposicao in ["alta", "parcial"]:
            nivel = 2
            motivos.append("Vento intenso.")

        elif vento >= 20:
            nivel = max(nivel, 1)
            motivos.append("Vento exige atencao.")

    # Regra de sensacao termica

    if sensacao is not None and exposicao in [
        "alta", "parcial"
    ]:

        limite_atencao = 30
        limite_desfavoravel = 35

        if ambiente == "externo" and intensidade == "intensa":
            limite_atencao = 28
            limite_desfavoravel = 32

        if sensacao >= limite_desfavoravel:
            nivel = 2
            motivos.append("Sensacao termica elevada.")

        elif sensacao >= limite_atencao:
            nivel = max(nivel, 1)
            motivos.append("Calor exige atencao.")

        elif sensacao < 10:
            nivel = max(nivel, 1)
            motivos.append("Temperatura percebida baixa.")

    # Classificacao final

    classificacoes = {
        0: "FAVORAVEL",
        1: "ATENCAO",
        2: "DESFAVORAVEL"
    }

    classificacao = classificacoes[nivel]

    if ausentes and nivel < 2:
        classificacao = "INCONCLUSIVO"

    if not motivos and not ausentes:
        motivos.append(
            "Nenhum limite experimental foi ultrapassado."
        )

    return {
        "modalidade": modalidade,
        "ambiente": ambiente,
        "transporte": transporte,
        "intensidade": intensidade,
        "exposicao": exposicao,
        "classificacao": classificacao,
        "motivos": motivos,
        "dados_ausentes": ausentes,
        "aviso": "Classificacao experimental de planejamento."
    }

if __name__ == "__main__":

    clima_teste = {
        "probabilidade_chuva_pct": 65,
        "probabilidade_tempestade_pct": 0,
        "vento_kmh": 12,
        "sensacao_termica_c": 25,
        "condicao": "Chuva fraca"
    }

    cenarios = [
        ("musculacao", "interno", "carro", "ATENCAO"),
        ("corrida", "externo", "pe", "DESFAVORAVEL"),
        ("ciclismo", "externo", "bicicleta", "DESFAVORAVEL"),
        ("yoga", "interno", "nenhum", "NAO_APLICAVEL"),
        ("musculacao", "interno", "metro", "ATENCAO")
    ]

    for modalidade, ambiente, transporte, esperado in cenarios:

        resultado = avaliar_condicoes(
            clima_teste,
            modalidade,
            ambiente,
            transporte
        )

        print("\nModalidade:", modalidade)
        print("Ambiente:", ambiente)
        print("Transporte:", transporte)
        print("Classificacao:", resultado["classificacao"])
        print("Motivos:", resultado["motivos"])

        assert resultado["classificacao"] == esperado

    print("\nTodos os cinco testes passaram!")
