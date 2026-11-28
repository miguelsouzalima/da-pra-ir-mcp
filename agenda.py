from versao import VERSAO

from pathlib import Path
from datetime import datetime, timedelta, timezone

from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# DA PRA IR? - v0.6.0
# Modulo de integracao com Google Calendar


PASTA_PROJETO = Path(__file__).resolve().parent

ARQUIVO_TOKEN = PASTA_PROJETO / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events.owned"
]


def obter_servico_agenda():
    """Conecta ao Google Calendar utilizando o token salvo."""

    if not ARQUIVO_TOKEN.exists():
        raise FileNotFoundError("Token nao encontrado.")

    credenciais = Credentials.from_authorized_user_file(
        str(ARQUIVO_TOKEN),
        SCOPES
    )

    if not credenciais.valid:

        if credenciais.refresh_token:

            credenciais.refresh(Request())

            ARQUIVO_TOKEN.write_text(
                credenciais.to_json(),
                encoding="utf-8"
            )

        else:
            raise RefreshError("Nova autorizacao necessaria.")

    return build(
        "calendar",
        "v3",
        credentials=credenciais,
        cache_discovery=False
    )


def consultar_periodo(inicio: str, fim: str) -> dict:
    """Consulta os periodos ocupados da agenda principal."""

    # Validar os horarios

    try:

        data_inicio = datetime.fromisoformat(inicio)
        data_fim = datetime.fromisoformat(fim)

        if (
            data_inicio.utcoffset() is None
            or data_fim.utcoffset() is None
        ):
            return {"erro": "Informe horarios com fuso."}

        if data_fim <= data_inicio:
            return {"erro": "Intervalo temporal invalido."}

        if data_fim - data_inicio > timedelta(days=7):
            return {
                "erro": "Consulte um periodo de ate sete dias."
            }

    except (ValueError, TypeError):
        return {"erro": "Data ou horario invalido."}

    # Consultar a agenda

    try:

        servico = obter_servico_agenda()

        ocupacoes = []
        pagina = None

        while True:

            resposta = servico.events().list(
                calendarId="primary",
                timeMin=data_inicio.isoformat(),
                timeMax=data_fim.isoformat(),
                singleEvents=True,
                orderBy="startTime",
                showDeleted=False,
                maxResults=250,
                pageToken=pagina,
                fields=(
                    "nextPageToken,"
                    "items(start,end,status,transparency)"
                )
            ).execute()

            for evento in resposta.get("items", []):

                if evento.get("status") == "cancelled":
                    continue

                if evento.get("transparency") == "transparent":
                    continue

                inicio_evento = evento.get("start", {})
                fim_evento = evento.get("end", {})

                ocupacoes.append({
                    "inicio": inicio_evento.get(
                        "dateTime",
                        inicio_evento.get("date")
                    ),
                    "fim": fim_evento.get(
                        "dateTime",
                        fim_evento.get("date")
                    ),
                    "dia_inteiro": "date" in inicio_evento,
                    "status": evento.get("status")
                })

            pagina = resposta.get("nextPageToken")

            if not pagina:
                break

        return {
            "fonte": "Google Calendar API",
            "agenda": "primary",
            "inicio_consultado": data_inicio.isoformat(),
            "fim_consultado": data_fim.isoformat(),
            "total_ocupacoes": len(ocupacoes),
            "conflito_identificado": bool(ocupacoes),
            "periodos_ocupados": ocupacoes,
            "aviso": (
                "Somente a agenda principal foi consultada. "
                "Nenhum evento foi criado ou alterado."
            )
        }

    except FileNotFoundError:
        return {
            "erro": "Token nao encontrado.",
            "acao": "Execute teste_agenda.py no terminal."
        }

    except RefreshError:
        return {
            "erro": "Autorizacao expirada ou revogada.",
            "acao": "Realize novamente a autorizacao OAuth."
        }

    except HttpError as erro:
        return {
            "erro": "Falha na consulta ao Google Calendar.",
            "status_http": erro.resp.status
        }

    except Exception as erro:
        return {
            "erro": "Falha na integracao com a agenda.",
            "tipo": type(erro).__name__
        }


def verificar_conexao_agenda() -> dict:
    """Verifica a autenticacao e o acesso a agenda."""

    agora = datetime.now(timezone.utc)

    resultado = consultar_periodo(
        agora.isoformat(),
        (agora + timedelta(hours=1)).isoformat()
    )

    if "erro" in resultado:
        return resultado

    return {
        "fonte": "Google Calendar API",
        "conectado": True,
        "autenticacao": "OAuth 2.0",
        "mensagem": "Google Calendar conectado com sucesso!",
        "agendamento_realizado": False
    }


# TESTES LOCAIS

if __name__ == "__main__":

    print("=" * 50)
    print(f"DA PRA IR? - AGENDA v{VERSAO}")
    print("=" * 50)

    conexao = verificar_conexao_agenda()

    print("\nTeste de conexao:")

    if conexao.get("conectado") is not True:
        print(conexao)
        raise SystemExit(1)

    print("APROVADO")

    agora = datetime.now(timezone.utc)

    resultado = consultar_periodo(
        agora.isoformat(),
        (agora + timedelta(hours=24)).isoformat()
    )

    if "erro" in resultado:
        print(resultado)
        raise SystemExit(1)

    print("\nTeste de consulta: APROVADO")

    print(
        "Ocupacoes nas proximas 24 horas:",
        resultado["total_ocupacoes"]
    )

    print(
        "Conflito identificado:",
        resultado["conflito_identificado"]
    )

    invalido = consultar_periodo(
        "2026-11-25T10:00:00-03:00",
        "2026-11-25T08:00:00-03:00"
    )

    assert "erro" in invalido

    print("Teste de intervalo invalido: APROVADO")

    invalido = consultar_periodo(
        "2026-11-25T08:00:00",
        "2026-11-25T10:00:00"
    )

    assert "erro" in invalido

    print("Teste de horario sem fuso: APROVADO")

    print("\nNenhum evento foi criado ou alterado.")
    print("Todos os quatro testes passaram!")
