# Exemplos de utilização — v1.0.2

Cole o `prompt_permanente.txt` nas instruções permanentes do projeto Claude e inicie uma conversa nova. Os exemplos abaixo são **roteiros a executar**, não novas evidências de execução. Informe data futura compatível com a previsão disponível.

1. **Planejamento completo:** Dá pra ir correr por 30 minutos no Parque da Aclimação, amanhã às 7h, saindo da Av. Paulista, 1578, a pé, intensidade moderada? Consulte minha disponibilidade se a agenda estiver autorizada.  Confirme o destino caso a ferramenta exija.
2. **Clima:** Consulte as próximas seis horas em São Paulo, coordenadas -23.5505, -46.6333. Apresente temperatura, sensação térmica, chuva, tempestade, vento, condições e fonte em painel inline. Não avalie como seguro sem contexto.
3. **Busca ambígua:** Localize o Parque da Aclimação, São Paulo, com tipo_local park. Apresente opções em painel inline e aguarde minha escolha se necessário.
4. **Alternativas:** Se a atividade planejada for desfavorável, sugira alternativas condicionadas à estrutura disponível, sem alterar o planejamento. Mostre em painel inline.
5. **Agenda:** Verifique se estou livre durante toda a janela de ida, treino e retorno. Não mostre detalhes de eventos, não agende nada.
6. **Agendamento controlado:** Prepare uma proposta para o planejamento confirmado com lembretes 30 e 10 minutos antes da saída. Apresente o cartão da proposta e o comando de autorização copiável. Aguarde minha autorização pessoal no terminal.
7. **Falhas:** Se uma API estiver indisponível, mostre a falha, as lacunas e as alternativas em painel inline. Não invente dados nem repita automaticamente operações de escrita.

Para testar a V1 sem credenciais, execute `python teste_cartao.py --demo` e abra `documentacao/Cartao_demonstracao.png`. A demonstração PNG é simulada e opcional. Veja evidências do painel nativo real na documentação. A primeira pergunta não precisa mencionar visualização; o prompt permanente define o formato.

8. **Exportação opcional:** Exporte meu planejamento em PNG para compartilhar. Não altere o plano nem consulte dados novamente se ainda forem adequados.
