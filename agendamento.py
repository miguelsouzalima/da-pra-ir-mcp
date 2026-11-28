from versao import VERSAO

import json
import re
import hashlib
import time

from pathlib import Path
from datetime import datetime, timezone, timedelta
from googleapiclient.errors import HttpError

from agenda import (
    consultar_periodo,
    obter_servico_agenda
)


# DA PRA IR? - v0.7.0
# Agendamento autorizado com lembretes


PASTA = Path(__file__).resolve().parent / ".agendamentos"

VALIDADE_AUTORIZACAO = 600
MAX_LEMBRETES = 5
MAX_ANTECEDENCIA = 1440


def validar_lembretes(lembretes):

    if lembretes is None:
        return []

    if not isinstance(lembretes, list):
        raise ValueError("Informe uma lista de minutos.")

    if len(lembretes) > MAX_LEMBRETES:
        raise ValueError("Maximo de cinco lembretes.")

    for minutos in lembretes:

        if type(minutos) is not int:
            raise ValueError(
                "Os lembretes devem ser numeros inteiros."
            )

        if not 1 <= minutos <= MAX_ANTECEDENCIA:
            raise ValueError(
                "Informe lembretes entre 1 e 1440 minutos."
            )

    return sorted(set(lembretes), reverse=True)


def validar_horarios_lembretes(inicio, lembretes):

    agora = datetime.now(timezone.utc)

    for minutos in lembretes:

        horario = inicio - timedelta(minutes=minutos)

        if horario <= agora:
            raise ValueError(
                "Um dos horarios de lembrete ja passou."
            )


def montar_lembretes(lembretes):

    return {
        "useDefault": False,
        "overrides": [
            {
                "method": "popup",
                "minutes": minutos
            }
            for minutos in validar_lembretes(lembretes)
        ]
    }


def gerar_identificador(dados):

    conteudo = json.dumps(
        dados,
        sort_keys=True,
        ensure_ascii=True
    )

    return hashlib.sha256(
        conteudo.encode("utf-8")
    ).hexdigest()


def carregar_proposta(identificador):

    if not re.fullmatch(r"[0-9a-f]{64}", identificador):
        raise ValueError("Identificador invalido.")

    arquivo = PASTA / f"{identificador}.json"

    dados = json.loads(
        arquivo.read_text(encoding="utf-8")
    )

    if gerar_identificador(dados) != identificador:
        raise ValueError("Proposta modificada.")

    return dados


def preparar_compromisso(
    titulo: str,
    inicio: str,
    fim: str,
    lembretes: list[int] | None = None
) -> dict:

    titulo = titulo.strip()

    if not titulo or len(titulo) > 150:
        return {"erro": "Titulo invalido."}

    try:

        data_inicio = datetime.fromisoformat(inicio)
        data_fim = datetime.fromisoformat(fim)

        if (
            data_inicio.utcoffset() is None
            or data_fim.utcoffset() is None
        ):
            return {"erro": "Informe horarios com fuso."}

        if data_inicio <= datetime.now(timezone.utc):
            return {"erro": "Horario de inicio ja passou."}

        if data_fim <= data_inicio:
            return {"erro": "Intervalo temporal invalido."}

        if data_fim - data_inicio > timedelta(hours=24):
            return {"erro": "Duracao superior a 24 horas."}

    except (ValueError, TypeError):
        return {"erro": "Data ou horario invalido."}

    # Validar lembretes

    try:

        lembretes = validar_lembretes(lembretes)

        validar_horarios_lembretes(
            data_inicio,
            lembretes
        )

    except ValueError as erro:
        return {"erro": str(erro)}

    # Consultar disponibilidade

    disponibilidade = consultar_periodo(inicio, fim)

    if "erro" in disponibilidade:
        return disponibilidade

    if disponibilidade.get("conflito_identificado") is not False:
        return {
            "erro": "Existe conflito ou disponibilidade incerta.",
            "agendamento_realizado": False
        }

    dados = {
        "titulo": titulo,
        "inicio": data_inicio.astimezone(
            timezone.utc
        ).isoformat(),
        "fim": data_fim.astimezone(
            timezone.utc
        ).isoformat(),
        "lembretes": lembretes
    }

    identificador = gerar_identificador(dados)

    PASTA.mkdir(exist_ok=True)

    arquivo = PASTA / f"{identificador}.json"

    try:

        with arquivo.open("x", encoding="utf-8") as destino:
            json.dump(dados, destino, indent=2)

    except FileExistsError:
        pass

    return {
        "identificador": identificador,
        "proposta": dados,
        "conflito_identificado": False,
        "autorizacao_necessaria": True,
        "agendamento_realizado": False,
        "comando_autorizacao": (
            ".\\.venv\\Scripts\\python.exe agendamento.py "
            + identificador
        )
    }


def autorizar_localmente(identificador):

    dados = carregar_proposta(identificador)

    inicio = datetime.fromisoformat(dados["inicio"])
    fim = datetime.fromisoformat(dados["fim"])

    lembretes = validar_lembretes(
        dados.get("lembretes", [])
    )

    print("\nDA PRA IR? - AUTORIZACAO HUMANA")
    print("Titulo:", dados["titulo"])
    print("Inicio:", inicio.astimezone().isoformat())
    print("Fim:", fim.astimezone().isoformat())
    print("Agenda: principal")

    print("\nLembretes solicitados:")

    if not lembretes:
        print("Nenhum lembrete.")

    for minutos in lembretes:

        horario = inicio - timedelta(minutes=minutos)

        print(
            "-",
            minutos,
            "minutos antes:",
            horario.astimezone().isoformat()
        )

    print("\nOperacao: criacao de compromisso")

    confirmacao = input(
        "\nDigite AUTORIZAR para permitir a criacao: "
    )

    if confirmacao != "AUTORIZAR":
        print("Operacao cancelada.")
        return

    if inicio <= datetime.now(timezone.utc):
        print("Horario de inicio ja passou.")
        return

    try:

        validar_horarios_lembretes(inicio, lembretes)

    except ValueError as erro:
        print(str(erro))
        return

    arquivo = PASTA / f"{identificador}.ok"

    arquivo.write_text(
        identificador,
        encoding="utf-8"
    )

    print("Autorizacao concedida por 10 minutos.")
    print("Nenhum evento foi criado nesta etapa.")


def _executar_agendamento(identificador: str) -> dict:

    try:

        dados = carregar_proposta(identificador)

        autorizacao = PASTA / f"{identificador}.ok"

        if not autorizacao.exists():
            return {
                "erro": "Autorizacao humana nao encontrada.",
                "agendamento_realizado": False
            }

        if autorizacao.read_text(
            encoding="utf-8"
        ) != identificador:

            return {"erro": "Autorizacao invalida."}

        idade = time.time() - autorizacao.stat().st_mtime

        if not 0 <= idade <= VALIDADE_AUTORIZACAO:

            autorizacao.unlink(missing_ok=True)

            return {
                "erro": "Autorizacao expirada.",
                "agendamento_realizado": False
            }

        inicio = datetime.fromisoformat(dados["inicio"])

        if inicio <= datetime.now(timezone.utc):
            return {"erro": "Horario de inicio ja passou."}

        lembretes = validar_lembretes(
            dados.get("lembretes", [])
        )

        validar_horarios_lembretes(
            inicio,
            lembretes
        )

        # Consumir autorizacao

        autorizacao.unlink()

        # Conferir novamente os conflitos

        disponibilidade = consultar_periodo(
            dados["inicio"],
            dados["fim"]
        )

        if "erro" in disponibilidade:
            return disponibilidade

        if disponibilidade.get(
            "conflito_identificado"
        ) is not False:

            return {
                "erro": "Conflito identificado antes da criacao.",
                "agendamento_realizado": False
            }

        servico = obter_servico_agenda()

        evento = {
            "id": identificador,
            "summary": dados["titulo"],
            "description": (
                "Compromisso criado pelo Da Pra Ir? "
                "mediante autorizacao humana. "
                "Confira as condicoes meteorologicas "
                "antes de sair."
            ),
            "start": {
                "dateTime": dados["inicio"]
            },
            "end": {
                "dateTime": dados["fim"]
            },
            "transparency": "opaque",
            "reminders": montar_lembretes(lembretes)
        }

        # Verificar novamente antes da escrita

        validar_horarios_lembretes(
            inicio,
            lembretes
        )

        if inicio <= datetime.now(timezone.utc):
            return {"erro": "Horario de inicio ja passou."}

        resposta = servico.events().insert(
            calendarId="primary",
            body=evento,
            sendUpdates="none"
        ).execute()

        if resposta.get("id") != identificador:
            return {
                "erro": "Criacao nao confirmada.",
                "acao": "Confira a agenda antes de repetir."
            }

        return {
            "fonte": "Google Calendar API",
            "agendamento_realizado": True,
            "evento_id": resposta.get("id"),
            "titulo": resposta.get("summary"),
            "inicio": resposta.get("start"),
            "fim": resposta.get("end"),
            "link": resposta.get("htmlLink"),

            "lembretes_solicitados": lembretes,
            "lembretes_registrados": resposta.get(
                "reminders"
            ),

            "aviso": (
                "O recebimento das notificacoes depende "
                "das configuracoes do dispositivo. "
                "Nao houve atualizacao automatica do clima."
            )
        }

    except FileNotFoundError:
        return {
            "erro": "Proposta ou autorizacao inexistente.",
            "agendamento_realizado": False
        }

    except ValueError as erro:
        return {
            "erro": str(erro),
            "agendamento_realizado": False
        }

    except HttpError as erro:

        if erro.resp.status == 409:
            return {
                "erro": "Identificador de evento ja existente.",
                "acao": "Confira o compromisso na agenda."
            }

        return {
            "erro": "Falha na Google Calendar API.",
            "status_http": erro.resp.status,
            "acao": "Confira a agenda antes de repetir."
        }

    except Exception as erro:
        return {
            "erro": "Falha na operacao.",
            "tipo": type(erro).__name__,
            "acao": "Confira a agenda antes de repetir."
        }




# ==========================================
# DA PRA IR? - CORRECAO v0.7.1
# Controle de concorrencia
# ==========================================

def executar_agendamento(identificador: str) -> dict:

    if not isinstance(identificador, str):
        return {
            "erro": "Identificador invalido.",
            "agendamento_realizado": False
        }

    if not re.fullmatch(r"[0-9a-f]{64}", identificador):
        return {
            "erro": "Identificador invalido.",
            "agendamento_realizado": False
        }

    trava = PASTA / f"{identificador}.lock"

    try:

        # Criacao exclusiva do diretorio de bloqueio

        trava.mkdir()

    except FileExistsError:

        return {
            "erro": "Agendamento em processamento.",
            "agendamento_realizado": False
        }

    except FileNotFoundError:

        return {
            "erro": "Proposta ou autorizacao inexistente.",
            "agendamento_realizado": False
        }

    except OSError:

        return {
            "erro": "Nao foi possivel adquirir o bloqueio.",
            "agendamento_realizado": False
        }

    try:

        # Executar a funcao original sob protecao

        return _executar_agendamento(identificador)

    finally:

        # Liberar o bloqueio mesmo em caso de erro

        try:
            trava.rmdir()

        except OSError:

            import sys

            print(
                "Aviso: falha ao liberar o bloqueio local.",
                file=sys.stderr
            )




# TESTES LOCAIS SEM CONSULTAR A API

def executar_testes():

    print("=" * 50)
    print(f"DA PRA IR? - LEMBRETES v{VERSAO}")
    print("=" * 50)

    assert validar_lembretes([30, 10]) == [30, 10]
    print("Teste 01 - Lembretes validos: APROVADO")

    assert validar_lembretes([10, 30, 10]) == [30, 10]
    print("Teste 02 - Normalizacao: APROVADO")

    assert validar_lembretes(None) == []
    assert validar_lembretes([]) == []
    print("Teste 03 - Sem lembretes: APROVADO")

    invalidos = [
        [-5],
        [0],
        [1441],
        [1, 2, 3, 4, 5, 6],
        ["30"],
        [2.5],
        [True],
        "30"
    ]

    for entrada in invalidos:

        try:
            validar_lembretes(entrada)

        except ValueError:
            continue

        raise AssertionError("Entrada invalida aceita.")

    print("Teste 04 - Entradas invalidas: APROVADO")

    lembretes_api = montar_lembretes([30, 10])

    assert lembretes_api == {
        "useDefault": False,
        "overrides": [
            {"method": "popup", "minutes": 30},
            {"method": "popup", "minutes": 10}
        ]
    }

    print("Teste 05 - Estrutura da API: APROVADO")

    proposta = {
        "titulo": "Teste academico",
        "inicio": "2026-11-26T11:00:00+00:00",
        "fim": "2026-11-26T13:00:00+00:00",
        "lembretes": [30, 10]
    }

    identificador_original = gerar_identificador(proposta)

    proposta["lembretes"] = [60]

    assert (
        gerar_identificador(proposta)
        != identificador_original
    )

    print("Teste 06 - Integridade da proposta: APROVADO")

    agora = datetime.now(timezone.utc)

    validar_horarios_lembretes(
        agora + timedelta(hours=2),
        [30, 10]
    )

    try:

        validar_horarios_lembretes(
            agora + timedelta(minutes=5),
            [30]
        )

    except ValueError:
        pass

    else:
        raise AssertionError("Lembrete passado aceito.")

    print("Teste 07 - Validacao temporal: APROVADO")

    print("\nNenhuma API foi consultada.")
    print("Nenhum evento foi criado ou alterado.")
    print("Todos os sete grupos de testes passaram!")


if __name__ == "__main__":

    import sys

    if len(sys.argv) != 2:

        print(f"DA PRA IR? - AGENDAMENTO v{VERSAO}")
        print("Informe o identificador da proposta.")
        print("Use --teste para executar os testes locais.")

    elif sys.argv[1] == "--teste":

        executar_testes()

    else:

        try:
            autorizar_localmente(sys.argv[1])

        except (ValueError, OSError) as erro:
            print("Falha na autorizacao:", str(erro))
