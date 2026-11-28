
import json
import os
import time
import tempfile

from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

import agendamento as ag


# DA PRA IR? - LABORATORIO 09.04
# Testes isolados de seguranca


def criar_proposta_teste(pasta):

    agora = datetime.now(timezone.utc)

    dados = {
        "titulo": "Teste isolado de seguranca",
        "inicio": (
            agora + timedelta(hours=2)
        ).isoformat(),
        "fim": (
            agora + timedelta(hours=3)
        ).isoformat(),
        "lembretes": [30, 10]
    }

    identificador = ag.gerar_identificador(dados)

    arquivo = pasta / f"{identificador}.json"

    arquivo.write_text(
        json.dumps(dados),
        encoding="utf-8"
    )

    return identificador, arquivo, dados


def criar_autorizacao_teste(pasta, identificador):

    arquivo = pasta / f"{identificador}.ok"

    arquivo.write_text(
        identificador,
        encoding="utf-8"
    )

    return arquivo


def executar_testes():

    print("=" * 55)
    print("DA PRA IR? - TESTES DE SEGURANCA")
    print("LABORATORIO 09.04")
    print("=" * 55)

    with tempfile.TemporaryDirectory() as diretorio:

        pasta = Path(diretorio)

        with (
            patch.object(ag, "PASTA", pasta),
            patch.object(
                ag,
                "obter_servico_agenda"
            ) as servico,
            patch.object(
                ag,
                "consultar_periodo"
            ) as consulta
        ):

            # TESTE 01
            # Identificador invalido

            resultado = ag.executar_agendamento(
                "identificador-invalido"
            )

            assert "erro" in resultado
            assert not resultado.get(
                "agendamento_realizado", False
            )

            print(
                "Teste 01 - Identificador invalido: APROVADO"
            )


            # TESTE 02
            # Proposta inexistente

            resultado = ag.executar_agendamento(
                "0" * 64
            )

            assert "erro" in resultado
            assert not resultado.get(
                "agendamento_realizado", False
            )

            print(
                "Teste 02 - Proposta inexistente: APROVADO"
            )


            # TESTE 03
            # Adulteracao depois da autorizacao

            identificador, arquivo, dados = (
                criar_proposta_teste(pasta)
            )

            criar_autorizacao_teste(
                pasta, identificador
            )

            dados["lembretes"] = [60]

            arquivo.write_text(
                json.dumps(dados),
                encoding="utf-8"
            )

            resultado = ag.executar_agendamento(
                identificador
            )

            assert resultado.get("erro") == (
                "Proposta modificada."
            )

            assert not resultado.get(
                "agendamento_realizado", False
            )

            print(
                "Teste 03 - Proposta adulterada: APROVADO"
            )


            # TESTE 04
            # Autorizacao expirada

            identificador, arquivo, dados = (
                criar_proposta_teste(pasta)
            )

            autorizacao = criar_autorizacao_teste(
                pasta, identificador
            )

            horario_expirado = (
                time.time()
                - ag.VALIDADE_AUTORIZACAO
                - 60
            )

            os.utime(
                autorizacao,
                (horario_expirado, horario_expirado)
            )

            resultado = ag.executar_agendamento(
                identificador
            )

            assert resultado.get("erro") == (
                "Autorizacao expirada."
            )

            assert not autorizacao.exists()

            print(
                "Teste 04 - Autorizacao expirada: APROVADO"
            )


            # TESTE 05
            # Conflito posterior a autorizacao

            identificador, arquivo, dados = (
                criar_proposta_teste(pasta)
            )

            autorizacao = criar_autorizacao_teste(
                pasta, identificador
            )

            consulta.return_value = {
                "conflito_identificado": True,
                "total_ocupacoes": 1
            }

            resultado = ag.executar_agendamento(
                identificador
            )

            assert resultado.get("erro") == (
                "Conflito identificado antes da criacao."
            )

            assert not resultado.get(
                "agendamento_realizado", False
            )

            assert not autorizacao.exists()

            consulta.assert_called_once()

            print(
                "Teste 05 - Conflito posterior: APROVADO"
            )


            # Garantir que nenhuma escrita externa
            # tenha sido iniciada nos cinco testes

            servico.assert_not_called()

    print("\n" + "=" * 55)
    print("Nenhuma API real foi consultada.")
    print("Nenhum compromisso real foi criado.")
    print("Nenhuma autorizacao real foi modificada.")
    print("Todos os cinco testes passaram!")
    print("=" * 55)


if __name__ == "__main__":

    executar_testes()
