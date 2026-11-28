from versao import VERSAO

from pathlib import Path
from datetime import datetime, timezone

from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# DA PRA IR? - v0.6.0
# Teste de autenticacao Google Calendar


PASTA_PROJETO = Path(__file__).resolve().parent

ARQUIVO_CREDENCIAIS = PASTA_PROJETO / "credentials.json"
ARQUIVO_TOKEN = PASTA_PROJETO / "token.json"


SCOPES = [
    "https://www.googleapis.com/auth/calendar.events.owned"
]


def autenticar_google():

    credenciais = None

    # Verificar se existe um token salvo

    if ARQUIVO_TOKEN.exists():

        credenciais = Credentials.from_authorized_user_file(
            str(ARQUIVO_TOKEN),
            SCOPES
        )

    # Verificar a validade das credenciais

    if not credenciais or not credenciais.valid:

        if (
            credenciais
            and credenciais.expired
            and credenciais.refresh_token
        ):

            print("Renovando token de acesso...")

            credenciais.refresh(Request())

        else:

            if not ARQUIVO_CREDENCIAIS.exists():

                raise FileNotFoundError(
                    "Arquivo credentials.json nao encontrado."
                )

            print("Iniciando autorizacao OAuth 2.0...")

            fluxo = InstalledAppFlow.from_client_secrets_file(
                str(ARQUIVO_CREDENCIAIS),
                SCOPES
            )

            credenciais = fluxo.run_local_server(port=0)

        # Salvar o token para consultas futuras

        ARQUIVO_TOKEN.write_text(
            credenciais.to_json(),
            encoding="utf-8"
        )

    return credenciais


def testar_agenda():

    print("=" * 50)
    print(f"DA PRA IR? - GOOGLE CALENDAR v{VERSAO}")
    print("=" * 50)

    try:

        credenciais = autenticar_google()

        print("\nAutenticacao OAuth 2.0 concluida!")
        print("Credenciais validas:", credenciais.valid)
        print("Token salvo:", ARQUIVO_TOKEN.exists())

        # Conectar ao Google Calendar

        servico = build(
            "calendar",
            "v3",
            credentials=credenciais
        )

        agora = datetime.now(timezone.utc).isoformat()

        # Consultar os proximos compromissos

        resposta = servico.events().list(
            calendarId="primary",
            timeMin=agora,
            maxResults=5,
            singleEvents=True,
            orderBy="startTime"
        ).execute()

        eventos = resposta.get("items", [])

        print("\nGoogle Calendar API conectada!")
        print("Eventos retornados:", len(eventos))

        if not eventos:
            print("Nenhum compromisso futuro encontrado.")

        print("\nNenhum evento foi criado ou alterado.")
        print("Teste de integracao: APROVADO")

    except HttpError as erro:

        print("Falha na Google Calendar API.")
        print("Status HTTP:", erro.resp.status)

    except FileNotFoundError:

        print("Arquivo credentials.json nao encontrado.")

    except RefreshError:

        print("Nao foi possivel renovar o token.")
        print("Uma nova autorizacao pode ser necessaria.")

    except Exception as erro:

        print("Falha durante a autenticacao.")
        print("Tipo do erro:", type(erro).__name__)


if __name__ == "__main__":
    testar_agenda()
