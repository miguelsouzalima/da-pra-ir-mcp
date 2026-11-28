from versao import VERSAO

import tempfile

from pathlib import Path
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch, Mock
from googleapiclient.errors import HttpError

import agendamento as ag

from teste_seguranca import (
    criar_proposta_teste,
    criar_autorizacao_teste
)


# DA PRA IR? - LABORATORIO 09.05
# Testes de regressao v0.7.1


def executar_cenario(cenario):

    with tempfile.TemporaryDirectory() as diretorio:

        pasta = Path(diretorio)

        with (
            patch.object(ag, "PASTA", pasta),
            patch.object(
                ag, "obter_servico_agenda"
            ) as servico,
            patch.object(
                ag, "consultar_periodo"
            ) as consulta
        ):

            identificador, arquivo, dados = (
                criar_proposta_teste(pasta)
            )

            autorizacao = criar_autorizacao_teste(
                pasta, identificador
            )

            trava = pasta / f"{identificador}.lock"

            consulta.return_value = {
                "conflito_identificado": False,
                "total_ocupacoes": 0
            }

            inserir = (
                servico.return_value
                .events.return_value.insert
            )

            executar = inserir.return_value.execute

            executar.return_value = {
                "id": identificador,
                "summary": dados["titulo"],
                "start": {
                    "dateTime": dados["inicio"]
                },
                "end": {
                    "dateTime": dados["fim"]
                },
                "reminders": ag.montar_lembretes(
                    dados["lembretes"]
                )
            }

            # TESTE 01 - REUTILIZACAO

            if cenario == 1:

                primeiro = ag.executar_agendamento(
                    identificador
                )

                segundo = ag.executar_agendamento(
                    identificador
                )

                assert primeiro.get(
                    "agendamento_realizado"
                ) is True

                assert segundo.get(
                    "agendamento_realizado"
                ) is False

                assert "erro" in segundo

                assert not autorizacao.exists()
                assert not trava.exists()

                inserir.assert_called_once()
                executar.assert_called_once()

                print(
                    "Teste 01 - Reutilizacao: APROVADO"
                )

            # TESTE 02 - HTTP 409

            elif cenario == 2:

                executar.side_effect = HttpError(
                    Mock(
                        status=409,
                        reason="Conflict"
                    ),
                    b'{"error":{"message":"Conflict"}}'
                )

                resultado = ag.executar_agendamento(
                    identificador
                )

                assert resultado.get("erro") == (
                    "Identificador de evento ja existente."
                )

                assert not resultado.get(
                    "agendamento_realizado", False
                )

                assert not autorizacao.exists()
                assert not trava.exists()

                inserir.assert_called_once()
                executar.assert_called_once()

                print(
                    "Teste 02 - HTTP 409: APROVADO"
                )

            # TESTE 03 - CONCORRENCIA

            elif cenario == 3:

                barreira = Barrier(2)

                mkdir_original = Path.mkdir

                def criar_bloqueio(
                    caminho, *args, **kwargs
                ):

                    if caminho == trava:
                        barreira.wait(timeout=5)

                    return mkdir_original(
                        caminho, *args, **kwargs
                    )

                with patch.object(
                    Path,
                    "mkdir",
                    criar_bloqueio
                ):

                    with ThreadPoolExecutor(
                        max_workers=2
                    ) as executor:

                        chamadas = [
                            executor.submit(
                                ag.executar_agendamento,
                                identificador
                            )
                            for _ in range(2)
                        ]

                        resultados = [
                            chamada.result()
                            for chamada in chamadas
                        ]

                sucessos = [
                    resultado
                    for resultado in resultados
                    if resultado.get(
                        "agendamento_realizado"
                    ) is True
                ]

                bloqueios = [
                    resultado
                    for resultado in resultados
                    if "erro" in resultado
                ]

                print("\n" + "=" * 55)
                print("DIAGNOSTICO DE CONCORRENCIA")
                print("=" * 55)

                for numero, resultado in enumerate(
                    resultados, start=1
                ):

                    print(f"\nSolicitacao {numero}:")
                    print(resultado)

                print(
                    "\nTotal de sucessos:",
                    len(sucessos)
                )

                print(
                    "Total de bloqueios:",
                    len(bloqueios)
                )

                print(
                    "Chamadas de insercao:",
                    inserir.call_count
                )

                print(
                    "Chamadas de execucao:",
                    executar.call_count
                )

                print(
                    "Autorizacao existente:",
                    autorizacao.exists()
                )

                print(
                    "Bloqueio existente:",
                    trava.exists()
                )

                print("=" * 55 + "\n")

                # CRITERIOS DE APROVACAO

                assert len(sucessos) == 1
                assert len(bloqueios) == 1

                assert bloqueios[0].get("erro") in (
                    "Agendamento em processamento.",
                    "Autorizacao humana nao encontrada."
                )

                assert sucessos[0].get(
                    "evento_id"
                ) == identificador

                assert not autorizacao.exists()
                assert not trava.exists()

                consulta.assert_called_once()
                inserir.assert_called_once()
                executar.assert_called_once()

                print(
                    "Teste 03 - Concorrencia: APROVADO"
                )


if __name__ == "__main__":

    print("=" * 55)
    print("DA PRA IR? - TESTES DE IDEMPOTENCIA")
    print(f"LABORATORIO 09.05 - v{VERSAO}")
    print("=" * 55)

    for cenario in (1, 2, 3):
        executar_cenario(cenario)

    print("\n" + "=" * 55)
    print("Nenhuma API real foi consultada.")
    print("Nenhum compromisso real foi criado.")
    print("Todos os tres testes passaram!")
    print("=" * 55)
