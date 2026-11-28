# Relatório técnico — Dá Pra Ir? | v1.0.2

**Projeto final:** Meu conector, minha vida. **Prazo:** 02/12/2026 às 23h59, LMS.

## Objetivo, problema e solução
Planejar atividade física pode exigir alternar entre aplicativos de previsão, mapas e agenda. O servidor integra dados e recomendações em um fluxo contextual, para quem quer começar ou manter uma rotina, com autonomia nas consultas e decisão humana em escolhas e agendamentos. Não pressupõe que o autor já pratique musculação. Não substitui avaliação médica ou de segurança.

## Arquitetura
Usuário → Claude Desktop → MCP stdio → servidor Python → módulos de clima, rotas, geolocalização, regras, planejamento e agenda → Google Weather, Routes, Geocoding v4, Places (New), Calendar. O servidor retorna dados estruturados; renderizadores usam Pillow para PNG sem chamada externa. Agenda usa OAuth próprio; quatro APIs Maps compartilham variável local. Código do pacote anterior foi preservado e revisado. 14 ferramentas registradas (12 anteriores + 2 visuais). Os cartões não são um aplicativo móvel funcional e não garantem autenticidade dos dados fornecidos pelo agente.

## Evidências e evolução
- Aulas 1–8: servidor, clima, rotas, localização, regras, planejamento, OAuth, autorização, lembretes. Aulas 9–10: segurança, qualidade, documentação e distribuição. Ver CHANGELOG.
- 25/11/2026: teste real de lembretes de 10 e 5 min; registro popup e capturas no telefone. A entrega futura depende do dispositivo.
- LAB-009.04/05: cinco grupos de segurança e três de idempotência; corrida de duas threads da mesma proposta inicialmente produziu duas inserções simuladas, depois lock permitiu uma inserção e bloqueou a outra. Sete grupos de lembretes; total anterior 15/15.
- LAB-009.06: chave anterior excluída conforme relato do autor; Weather e Routes HTTP 200 no terminal; cinco APIs responderam no Claude. Busca retornou estádio e bairro antes de consulta refinada (nome + Brasil + park); confirmação respeitada nos cenários com instrução explícita. Rota de 3,657 km e 51,2 min, a pé. Código e token apresentaram escopo calendar.events.owned. Não se verificou diretamente no Google a identidade da chave. Observação OBS-009.03: Claude deixou de solicitar permissões repetitivas em consultas, causa não confirmada; revisão de permissões ainda necessária.
- LAB-009.08–10: 57 dependências fixadas, reinstaladas no Windows/Python 3.15.2; zero divergências, pip check sem conflitos e importações aprovadas. .env.example sem valor, .gitignore e README criados pelo autor. Nesta distribuição README reconstruído a partir do código e registros.
- Auditoria: ZIP de origem incluía credenciais, ambientes e dados locais. Distribuição usa lista de arquivos permitidos, sem esses conteúdos. Rotação/revogação novamente recomendada, não confirmada. Não utilizar segredos do ZIP.

## V1 — validação local de distribuição
Em Linux/Python 3.13, executados 5 testes de regras, 14 de alternativas e 6 de planejamento (25); 7 grupos de lembretes, 5 segurança, 3 idempotência, 8 regressão com dependências MCP/Google simuladas (23); 5 testes do renderizador PNG (5). Total **53 cenários/grupos reportados**, não cobertura percentual nem nota. Registro MCP simulado verificou 14 registros. Compilação sintática aprovada. PNG demonstrativo produzido com Pillow 12.3.0. Sem chamadas externas ou agendamentos reais. O teste do MCP real e a instalação das 58 dependências no Windows, visualização nativa pelo Claude, permissão persistente de consulta e nova regressão das cinco APIs permanecem pendentes. Ver `Resultados_testes.txt`. Os testes com mocks não provam integração real.

## Riscos e limites
| Risco | Controle / ressalva |
|---|---|
| Segredos no ZIP original | Excluir do pacote, titular deve rotacionar chave e revogar OAuth; não basta apagar token local |
| Injeção de prompt | Dados externos não são instruções; dois cenários anteriores; proteção não universal |
| Destino incorreto | Filtro de tipo e confirmação orientada pelo agente; não é imposição de segurança independente |
| Duplicidade | ID determinístico, lock por proposta e HTTP 409; crash e propostas diferentes não testados |
| Agenda | Escopo restrito, agenda principal, autorização pessoal e nova consulta de conflitos |
| Clima/rotas | Dados estimados e incompletos; motivos e alertas explícitos |
| Saída visual | PNG local, não prova origem; host pode não mostrar; caminho local ou texto essencial como fallback |
| Reprodutibilidade | 57 dependências originais confirmadas no Windows; Pillow novo exige teste no ambiente final |

## Escopo oficial
Servidor Python/MCP e problema particular: atendidos no código. Scripts, requirements, prompts de uso, perguntas/respostas e apresentação PDF de sete páginas: incluídos. ZIP sanitizado: distribuição preparada. Skill: não criada, opcional. LMS: envio pelo aluno ainda pendente. GitHub é distribuição opcional; app responsivo não foi implementado. A apresentação é o panfleto obrigatório; este relatório complementar não faz parte do limite de sete páginas do panfleto.

## Atualização v1.0.1 — Visual Experience
- Evidências do autor em 26/11/2026: Google Weather, Routes, Geocoding e Places responderam HTTP 200 na V1.0.0; Calendar OAuth com escopo calendar.events.owned retornou cinco eventos e informou ausência de criação/alteração. Erros InvalidClientError e HTTP 403 superados na execução posterior; causa exata do último 403 não confirmada.
- A v1.0.1 preserva o código funcional de integração e os contratos MCP; altera a apresentação e a versão central. O anel indica a probabilidade máxima de chuva no treino, não segurança. O gráfico usa apenas instantes e temperaturas presentes nos dados, sem simular intervalos ausentes. Consultas avulsas são cartões com blocos de texto, não gráficos especializados.
- Regressão executada nesta distribuição: 25 cenários/grupos de regras, alternativas e planejamento; 23 de segurança, lembretes, idempotência e regressão com MCP/Google simulados; sete do renderizador. Total 55. Nenhuma chamada externa nesta atualização.
- A demonstração PNG é simulada. O flyer usa um recorte do cartão para legibilidade, mantendo sete páginas. Validação visual no Claude/Windows e confirmação da rotação/revogação anterior permanecem pendentes.

## Fechamento v1.0.2 — 27/11/2026
Os parágrafos anteriores são registros históricos; pendências de versões anteriores não representam o estado atual. Na v1.0.2, a apresentação padrão passou a ser Custom Visuals (HTML/SVG inline criado pelo Claude). O servidor retorna dados estruturados e oferece PNG opcional. O cliente pode não disponibilizar a visualização nativa em toda sessão; fallback textual acessível. Não é MCP Apps próprio. O prompt é uma orientação comportamental, não um controle de segurança independente.

### Incidentes de aceitação
- V1-001/002: InvalidClientError e usuário de teste não autorizado. Novo cliente OAuth e cadastro de usuário de teste permitiram autenticação. V1-003: HTTP 403 depois do consentimento, depois consulta bem-sucedida; causa exata não comprovada. Escopo calendar.events.owned confirmado. Weather/Routes/Geocoding/Places HTTP 200 e Calendar cinco eventos retornados, sem escrita (26/11).
- BUG-010.01: Claude via apenas 12 ferramentas; teste independente list_tools retornou 14 e sete testes visuais Windows passaram em 2,000 s. Processos apontavam para smart-gym-planner apesar da configuração Roaming atualizada. Identificado Claude empacotado e diretório Claude-Data correspondente; após ajuste, ferramenta visual executou e retornou miniatura/PNG da V1.0.1. PNG não apareceu em tamanho completo; adotado Custom Visuals e painel inline demonstrado. Não foi necessário alterar API ou regras.
- BUG-010.02: autorização AUTORIZAR no terminal, validade 10 min, proposta para 28/11 das 17h09 às 19h25, corrida das 18h às 18h30 e lembrete 30 min antes (16h39). Claude mostrou sucesso; link inicial não abriu. Consulta direta de leitura à API encontrou 1 evento correspondente, início/fim corretos e status confirmed. Autor confirmou que apareceu no calendário. Causa do link inicial não determinada; não houve nova escrita para diagnóstico. Persistência do lembrete final e entrega futura não comprovadas. Não confundir com plano das 08h, desfavorável, apresentado em outra etapa.

### Aceitação visual e limites
Painéis de confirmação e treino completo inline observados com solicitação explícita; proposta e resultado do agendamento renderizados automaticamente no cenário apresentado. Plano histórico das 08h: chuva máxima 60% ida, 45% treino, 65% volta; 17,9 °C no treino, vento 5 km/h, tempestade 10%; 07h08–08h ida, 08h–08h30 treino, 08h30–09h24 volta; sem conflito identificado na janela consultada. Classificação desfavorável preservada. Gráficos e números são capturas do Claude, não auditoria de cada retorno bruto. Não se garante renderização em todas as perguntas. Evidências em `evidencias/`.

### Encerramento das aulas
01 fundamentos e arquitetura; 02 servidor MCP e prompt; 03 previsão; 04 mobilidade e avaliação; 05 geolocalização e busca; 06 alternativas e planejamento; 07 agenda OAuth e autorização; 08 lembretes; 09 segurança, concorrência e qualidade; 10 documentação, experiência visual, aceitação e distribuição. Roteiro interno do projeto, não currículo oficial. O presente pacote consolida registros históricos, não reproduz todas as conversas originais.

### Distribuição
Base sanitizada v1.0.1; alterações v1.0.2 em versão central, instruções e documentação. Nenhuma credencial real ou agenda foi acessada durante a montagem. Conferir checklist, arquivo de requisitos e publicação segura; nenhum envio ao LMS ou GitHub efetuado. Licença não definida. Revogação integral das credenciais anteriormente compartilhadas não foi comprovada; não publicar backups nem históricos privados.
