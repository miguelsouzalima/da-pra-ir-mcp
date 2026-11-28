from versao import VERSAO

from datetime import datetime, timedelta

from regras import avaliar_condicoes


# DA PRA IR? - v0.5.3
# Motor de planejamento temporal e rastreabilidade


PRIORIDADES = {
    "NAO_APLICAVEL": 0,
    "FAVORAVEL": 1,
    "ATENCAO": 2,
    "INCONCLUSIVO": 3,
    "DESFAVORAVEL": 4
}


def consolidar_classificacoes(classificacoes):
    """Retorna a classificacao mais restritiva."""

    if not classificacoes:
        return "INCONCLUSIVO"

    return max(
        classificacoes,
        key=lambda valor: PRIORIDADES[valor]
    )


def calcular_horarios(
    inicio_treino,
    duracao_treino_min,
    ida_segundos,
    volta_segundos
):
    """Calcula a janela completa da atividade."""

    fim_treino = inicio_treino + timedelta(
        minutes=duracao_treino_min
    )

    return {
        "saida": inicio_treino - timedelta(
            seconds=ida_segundos
        ),
        "inicio_treino": inicio_treino,
        "fim_treino": fim_treino,
        "chegada": fim_treino + timedelta(
            seconds=volta_segundos
        )
    }


def avaliar_janela(
    previsao,
    inicio,
    fim,
    modalidade,
    ambiente,
    transporte,
    intensidade=None
):
    """Avalia todos os intervalos de uma janela."""

    if inicio.tzinfo is None or fim.tzinfo is None:
        return {"erro": "Informe horarios com fuso."}

    if fim <= inicio:
        return {"erro": "Intervalo temporal invalido."}

    # Validar os parametros da atividade

    validacao = avaliar_condicoes(
        {},
        modalidade,
        ambiente,
        transporte,
        intensidade
    )

    if "erro" in validacao:
        return validacao

    if validacao["classificacao"] == "NAO_APLICAVEL":
        return {
            "classificacao": "NAO_APLICAVEL",
            "cobertura_completa": None,
            "avaliacoes": []
        }

    intervalos = []
    avaliacoes = []

    # Selecionar os intervalos meteorologicos

    for clima in previsao.get("previsoes", []):

        try:
            intervalo = clima["intervalo_utc"]

            comeco = datetime.fromisoformat(
                intervalo["startTime"]
            )

            termino = datetime.fromisoformat(
                intervalo["endTime"]
            )

            if comeco.tzinfo is None or termino.tzinfo is None:
                continue

            if termino <= comeco:
                continue

        except (KeyError, ValueError, TypeError):
            continue

        if comeco < fim and termino > inicio:
            intervalos.append(
                (comeco, termino, clima)
            )

    intervalos.sort(key=lambda item: item[0])

    cursor = inicio
    cobertura_completa = True
    classificacoes = []

    # Avaliar o clima de cada intervalo

    for comeco, termino, clima in intervalos:

        if comeco > cursor:
            cobertura_completa = False

        cursor = max(cursor, termino)

        resultado = avaliar_condicoes(
            clima,
            modalidade,
            ambiente,
            transporte,
            intensidade
        )

        classificacao = resultado.get(
            "classificacao", "INCONCLUSIVO"
        )

        classificacoes.append(classificacao)

        # Rastreabilidade meteorologica - v0.5.3

        avaliacoes.append({
            "inicio": comeco.isoformat(),
            "fim": termino.isoformat(),

            "contexto_avaliacao": (
                "deslocamento"
                if transporte != "nenhum"
                else "atividade_esportiva"
            ),

            "dados_meteorologicos": {
                "condicao": clima.get("condicao"),

                "temperatura_c": clima.get(
                    "temperatura_c"
                ),

                "sensacao_termica_c": clima.get(
                    "sensacao_termica_c"
                ),

                "probabilidade_chuva_pct": clima.get(
                    "probabilidade_chuva_pct"
                ),

                "probabilidade_tempestade_pct": clima.get(
                    "probabilidade_tempestade_pct"
                ),

                "precipitacao_mm": clima.get(
                    "precipitacao_mm"
                ),

                "vento_kmh": clima.get(
                    "vento_kmh"
                )
            },

            "resultado": resultado
        })

    # Verificar periodos sem previsao

    if cursor < fim:
        cobertura_completa = False

    if not cobertura_completa:
        classificacoes.append("INCONCLUSIVO")

    return {
        "classificacao": consolidar_classificacoes(
            classificacoes
        ),
        "cobertura_completa": cobertura_completa,
        "avaliacoes": avaliacoes
    }


# =============================================
# TESTES AUTOMATIZADOS
# =============================================

if __name__ == "__main__":

    print("=" * 50)
    print(f"DA PRA IR? - PLANEJAMENTO v{VERSAO}")
    print("=" * 50)

    inicio = datetime.fromisoformat(
        "2026-11-25T08:00:00-03:00"
    )

    horarios = calcular_horarios(
        inicio,
        60,
        1800,
        2400
    )

    # TESTE 01 - Calculo de horarios

    assert horarios["saida"].strftime("%H:%M") == "07:30"

    assert horarios["fim_treino"].strftime("%H:%M") == "09:00"

    assert horarios["chegada"].strftime("%H:%M") == "09:40"

    print("\nTeste de horarios: APROVADO")
    print("Saida:", horarios["saida"])
    print("Inicio:", horarios["inicio_treino"])
    print("Fim:", horarios["fim_treino"])
    print("Chegada:", horarios["chegada"])

    # Dados meteorologicos simulados para os testes

    clima_teste = {
        "temperatura_c": 23,
        "probabilidade_chuva_pct": 5,
        "probabilidade_tempestade_pct": 0,
        "precipitacao_mm": 0,
        "vento_kmh": 10,
        "sensacao_termica_c": 24,
        "condicao": "Ensolarado"
    }

    previsao_teste = {
        "previsoes": [
            {
                **clima_teste,
                "intervalo_utc": {
                    "startTime": "2026-11-25T11:00:00Z",
                    "endTime": "2026-11-25T12:00:00Z"
                }
            }
        ]
    }

    # TESTE 02 - Clima favoravel

    resultado = avaliar_janela(
        previsao_teste,
        horarios["inicio_treino"],
        horarios["fim_treino"],
        "corrida",
        "externo",
        "nenhum",
        "intensa"
    )

    assert resultado["classificacao"] == "FAVORAVEL"
    assert resultado["cobertura_completa"] is True

    print("Teste de clima favoravel: APROVADO")

    # TESTE 03 - Rastreabilidade meteorologica

    avaliacao = resultado["avaliacoes"][0]

    assert (
        avaliacao["contexto_avaliacao"]
        == "atividade_esportiva"
    )

    assert avaliacao["dados_meteorologicos"] == clima_teste

    resultado_deslocamento = avaliar_janela(
        previsao_teste,
        horarios["inicio_treino"],
        horarios["fim_treino"],
        "corrida",
        "interno",
        "bicicleta",
        "moderada"
    )

    assert (
        resultado_deslocamento["avaliacoes"][0]
        ["contexto_avaliacao"] == "deslocamento"
    )

    print("Teste de rastreabilidade: APROVADO")

    # TESTE 04 - Simular tempestade

    previsao_teste["previsoes"][0][
        "probabilidade_tempestade_pct"
    ] = 70

    resultado = avaliar_janela(
        previsao_teste,
        horarios["inicio_treino"],
        horarios["fim_treino"],
        "corrida",
        "externo",
        "nenhum"
    )

    assert resultado["classificacao"] == "DESFAVORAVEL"

    print("Teste de tempestade: APROVADO")

    # TESTE 05 - Ausencia de previsao

    resultado = avaliar_janela(
        {"previsoes": []},
        horarios["inicio_treino"],
        horarios["fim_treino"],
        "corrida",
        "externo",
        "nenhum"
    )

    assert resultado["classificacao"] == "INCONCLUSIVO"
    assert resultado["cobertura_completa"] is False

    print("Teste de dados ausentes: APROVADO")

    # TESTE 06 - Prioridade das classificacoes

    assert consolidar_classificacoes([
        "FAVORAVEL",
        "ATENCAO",
        "DESFAVORAVEL"
    ]) == "DESFAVORAVEL"

    print("Teste de prioridade: APROVADO")

    print("\n" + "=" * 50)
    print("Todos os seis grupos de testes passaram!")
    print("=" * 50)
