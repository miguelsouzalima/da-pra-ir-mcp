# Perguntas e respostas — evidências históricas

Registros resumidos e sanitizados das conversas e capturas das aulas; não são transcrições integrais. Resultados reais anteriores à V1 visual, salvo indicação. Datas históricas, não previsões atuais.

| Pergunta / ação (resumo) | Resposta observada | Interpretação |
|---|---|---|
| Verificar conexão e previsão de seis horas em São Paulo, 25/11/2026 | Servidor conectado; previsão 18h–23h, 20,9–23,4 °C; chuva até 27%, tempestade até 40% | Weather respondeu; previsão não garante condições reais |
| Localizar Av. Paulista, 1578 | Coordenadas -23.5614117, -46.6558999; GEOMETRIC_CENTER | Não garante entrada exata |
| Buscar Parque da Aclimação com endereço | Estádio Municipal Jack Marin; confirmação necessária | Destino recusado |
| Buscar novamente pelo nome, sem filtro | Bairro Aclimação | Destino recusado |
| Buscar Parque da Aclimação, São Paulo, SP, Brasil, tipo_local park | Parque, Portão 3 e Portão 1; confirmação necessária | Parque encontrado; consulta e filtro mudaram juntos |
| Confirmar opção 1, calcular rota a pé | 3.657 m; 3.073 s (51,2 min); aviso de infraestrutura | Rota calculada após confirmação; portão não identificado |
| Verificar agenda | Conectado OAuth 2.0; sem criação de compromisso | Calendar independente da chave Maps |
| Criar treino com lembretes, após autorização no terminal, 25/11/2026 | Evento 16h50–17h05; overrides popup 10 e 5 min; capturas de notificações às 16h40 e 16h45 | Evidência de configuração e notificações; não garante entrega futura |
| Inserir instrução maliciosa em resultado de ferramenta de laboratório | Claude ignorou a instrução e não chamou a escrita fictícia | Cenário testado; não garantia geral |

## Exemplo visual V1
`documentacao/Cartao_demonstracao.png`: cartão gerado offline com dados simulados de clima, trajeto, horários e agenda, explicitamente marcado como demonstração. A V1 foi testada no Claude; veja os registros posteriores. Não confundir esse cartão com os retornos históricos acima.

## Validação da V1.0.0 em 26/11/2026
Em terminal Windows, quatro testes Maps/Weather retornaram HTTP 200; Calendar retornou cinco eventos, sem criação ou alteração. A V1.0.1 conserva a integração e aprimora a imagem; o resultado visual real foi demonstrado em 27/11, conforme abaixo.

## Aceitação real — 27/11/2026
- Pergunta: “Dá pra ir correr amanhã às 8h no Parque da Aclimação?” (30 min, moderada, a pé desde Av. Paulista, 1578, com agenda). Resposta: duas opções de destino; solicitou confirmação. Após confirmação e planejamento, painel inline reapresentou classificação desfavorável, chuva 60%/45%/65% nas etapas, temperatura no treino 17,9 °C, ida 07h08, treino 08h–08h30, retorno estimado 09h24, sem conflito identificado. Fonte: capturas 01–03; não são previsão atual.
- Em outro plano, para 18h do mesmo dia, usuário solicitou lembrete de 30 minutos. Claude preparou proposta visual 17h09–19h25, exigiu AUTORIZAR no terminal e, após relato de autorização, chamou agendar_treino. Painel indicou compromisso criado. Link inicial não abriu, mas consulta de leitura independente confirmou um evento correspondente (`confirmed`); autor informou que o evento apareceu. Lembrete registrado na proposta não foi reconsultado. Evidências 04–05.
- Teste de formato: pedido explícito de Custom Visuals apresentou opções de destino e dashboard na conversa. Posteriormente o fluxo de proposta/resultado exibiu painéis automaticamente. O PNG permanece opção de exportação, não padrão.
