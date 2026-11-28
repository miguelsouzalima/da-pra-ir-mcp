from versao import VERSAO

import unicodedata
from regras import MODALIDADES


# DÁ PRA IR? - v0.5.1
# Motor de recomendacoes adaptativas


ALTERNATIVAS = {
    "musculacao": [
        "Utilizar a academia do condominio, caso tenha acesso.",
        "Realizar um treino adaptado aos equipamentos de casa."
    ],
    "corrida": [
        "Utilizar uma esteira, caso esteja disponivel.",
        "Realizar atividade aerobica em ambiente interno."
    ],
    "caminhada": [
        "Caminhar em um ambiente coberto e apropriado."
    ],
    "ciclismo": [
        "Utilizar uma bicicleta ergometrica, se disponivel.",
        "Realizar uma atividade de spinning em local protegido."
    ],
    "calistenia": [
        "Adaptar os exercicios de peso corporal para casa."
    ],
    "funcional": [
        "Realizar treino funcional em casa, conforme o espaco."
    ],
    "natacao": [
        "Utilizar uma piscina coberta, caso tenha acesso.",
        "Reagendar a atividade."
    ],
    "futebol": [
        "Utilizar uma quadra coberta, caso esteja disponivel.",
        "Realizar uma atividade tecnica individual adaptada."
    ],
    "yoga": [
        "Praticar yoga em casa.",
        "Acompanhar uma videoaula adequada ao seu nivel."
    ],
    "outro": [
        "Buscar uma atividade compativel em ambiente protegido."
    ]
}


# Normalizacao das entradas

def normalizar_texto(texto: str) -> str:
    """Normaliza textos recebidos pelo servidor."""

    texto = texto.strip().lower()

    texto = unicodedata.normalize("NFKD", texto)

    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )

    return texto


# Motor de recomendacoes

def recomendar_alternativas(
    modalidade: str,
    classificacao: str
) -> dict:

    """Sugere alternativas conforme a avaliacao meteorologica."""

    modalidade = normalizar_texto(modalidade)

    classificacao = normalizar_texto(
        classificacao
    ).upper().replace(" ", "_")

    # Validar modalidade

    if modalidade not in MODALIDADES:
        return {
            "erro": "Modalidade invalida.",
            "modalidades_aceitas": list(MODALIDADES.keys())
        }

    # Validar classificacao

    classificacoes_validas = [
        "FAVORAVEL",
        "ATENCAO",
        "DESFAVORAVEL",
        "INCONCLUSIVO",
        "NAO_APLICAVEL"
    ]

    if classificacao not in classificacoes_validas:
        return {
            "erro": "Classificacao invalida.",
            "classificacoes_aceitas": classificacoes_validas
        }

    alternativas = []

    # Cenario favoravel

    if classificacao == "FAVORAVEL":

        mensagem = (
            "Nenhum limite meteorologico experimental "
            "foi ultrapassado no intervalo avaliado."
        )

    # Dados insuficientes

    elif classificacao == "INCONCLUSIVO":

        mensagem = (
            "Dados insuficientes para avaliar o planejamento."
        )

        alternativas.append(
            "Consultar novamente os dados meteorologicos."
        )

    # Avaliacao externa nao aplicavel

    elif classificacao == "NAO_APLICAVEL":

        mensagem = (
            "A avaliacao meteorologica externa nao se "
            "aplica a este cenario."
        )

    # Condicoes adversas

    else:

        if classificacao == "ATENCAO":
            mensagem = (
                "O planejamento original exige atencao."
            )
        else:
            mensagem = (
                "Considere adaptar o planejamento original."
            )

        alternativas.append(
            "Buscar outro horario e avaliar a previsao correspondente."
        )

        alternativas.extend(
            ALTERNATIVAS[modalidade]
        )

    # Retorno padronizado

    return {
        "modalidade": modalidade,
        "classificacao_original": classificacao,
        "mensagem": mensagem,
        "alternativas": alternativas,
        "confirmacao_necessaria": bool(alternativas),
        "aviso": (
            "Sugestoes condicionadas aos recursos do usuario. "
            "Nenhuma atividade foi alterada ou agendada. "
            "Observe os alertas meteorologicos oficiais."
        )
    }


# TESTES AUTOMATIZADOS

if __name__ == "__main__":

    print("=" * 50)
    print(f"DA PRA IR? - TESTES v{VERSAO}")
    print("=" * 50)

    cenarios = [
        ("musculacao", "DESFAVORAVEL", True),
        ("yoga", "DESFAVORAVEL", True),
        ("corrida", "ATENCAO", True),
        ("ciclismo", "FAVORAVEL", False),
        ("natacao", "INCONCLUSIVO", True),
        ("funcional", "NAO_APLICAVEL", False)
    ]

    # Testes comportamentais

    for modalidade, classificacao, esperado in cenarios:

        resultado = recomendar_alternativas(
            modalidade,
            classificacao
        )

        print("\nModalidade:", modalidade)
        print("Classificacao:", classificacao)
        print("Mensagem:", resultado["mensagem"])

        for alternativa in resultado["alternativas"]:
            print("-", alternativa)

        assert bool(resultado["alternativas"]) == esperado

        if classificacao == "INCONCLUSIVO":
            assert len(resultado["alternativas"]) == 1

    # Testes de entradas invalidas

    assert "erro" in recomendar_alternativas(
        "inexistente", "FAVORAVEL"
    )

    assert "erro" in recomendar_alternativas(
        "corrida", "INVALIDO"
    )

    # Testes de normalizacao

    print("\nExecutando testes de normalizacao...")

    assert recomendar_alternativas(
        "Musculação", "DESFAVORAVEL"
    )["modalidade"] == "musculacao"

    assert recomendar_alternativas(
        "YOGA", "desfavoravel"
    )["modalidade"] == "yoga"

    assert recomendar_alternativas(
        "  Corrida  ", "Atenção"
    )["classificacao_original"] == "ATENCAO"

    assert recomendar_alternativas(
        "CICLISMO", "Favorável"
    )["alternativas"] == []

    assert recomendar_alternativas(
        "Natação", "Inconclusivo"
    )["modalidade"] == "natacao"

    assert "modalidades_aceitas" in recomendar_alternativas(
        "inexistente", "FAVORAVEL"
    )

    print("\n" + "=" * 50)
    print("Todos os quatorze testes passaram!")
    print("=" * 50)
