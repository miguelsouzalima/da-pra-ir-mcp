# Dá Pra Ir? — v1.0.2

**Seu treino começa antes de sair de casa.**

Projeto acadêmico «Meu conector, minha vida». Servidor MCP local em Python que auxilia o planejamento de atividades físicas internas ou externas, integrando clima, deslocamento, localização, regras experimentais e agenda. A v1.0.2 usa Custom Visuals do Claude como apresentação principal, com dashboards inline e exportação PNG opcional. O servidor mantém resultados estruturados e as 14 ferramentas.

## Conteúdo
- `daprair.py`: registro MCPServer via stdio; 12 ferramentas originais e 2 renderizadores visuais.
- `regras.py`, `alternativas.py`, `planejamento.py`: regras e planejamento.
- `agenda.py`, `agendamento.py`: OAuth, disponibilidade, propostas e agendamento autorizado.
- `cartao.py`, `versao.py`: renderização local e versão.
- `requirements.txt`: 57 versões do ambiente Windows validado + Pillow 12.3.0 (novo).
- `prompts/`: instruções permanentes e exemplos, com evidências históricas.
- `documentacao/`: relatório, evidências resumidas e demonstração visual.
- `Apresentacao_DaPraIr.pdf`: panfleto acadêmico de sete páginas.

## Instalação (Windows, PowerShell)
Pré-requisitos: Python 3.15.2 (versão observada nos testes do autor), Claude Desktop, internet, conta e projeto Google Cloud próprios. Use uma pasta nova para não sobrescrever a instalação anterior. Abra o terminal nessa pasta:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "from mcp.server.mcpserver import MCPServer, Image; import PIL; print('IMPORTACOES: OK')"
```

A reprodução das 57 dependências originais foi confirmada em um segundo ambiente Windows. Pillow foi acrescentado na V1; no Windows, os sete testes visuais passaram e a sessão MCP disponibilizou 14 ferramentas. A instalação limpa de todas as 58 dependências em outra máquina não foi comprovada. Não atualize dependências indiscriminadamente. O pacote inclui dependência Windows (`pywin32`); não promete compatibilidade universal.

## Credenciais próprias
Habilite Google Weather API, Routes API, Geocoding API (v4), Places API (New) e Calendar API; configure faturamento quando necessário e acompanhe cotas. Crie uma chave própria, restrita às quatro APIs Maps necessárias. Copie `.env.example` para `.env` em uma instalação nova (`Copy-Item .env.example .env`), preencha somente `GOOGLE_WEATHER_API_KEY`. Não compartilhe a chave. Apesar do nome, ela serve às quatro APIs Maps. Calendar usa OAuth separado.

Para Calendar, configure a tela de consentimento e um cliente OAuth de aplicativo para computador; se o projeto estiver em teste, adicione a conta como usuário de teste quando necessário. Salve o arquivo obtido como `credentials.json` na raiz. Execute:

```powershell
.\.venv\Scripts\python.exe teste_agenda.py
```

O script inicia o consentimento no navegador, salva `token.json` e consulta eventos sem criar nenhum. Escopo: `https://www.googleapis.com/auth/calendar.events.owned`. O módulo de produção espera o token já criado. Não envie `.env`, `credentials.json`, `token.json`, `.agendamentos/` ou `.cartoes/`. A rotação da chave e a revogação do OAuth anteriormente compartilhados são responsabilidade do titular; use credenciais novas antes de testes externos.

## Claude Desktop
Configure `claude_desktop_config.json` (Windows: `%APPDATA%\Claude\claude_desktop_config.json`, ou configurações de desenvolvedor do aplicativo). Preserve outros servidores. Exemplo, substituindo ambos os caminhos pelos reais:

```json
{"mcpServers":{"daprair":{"command":"C:\\CAMINHO\\smart-gym-planner\\.venv\\Scripts\\python.exe","args":["C:\\CAMINHO\\smart-gym-planner\\daprair.py"]}}}
```

Em instalações empacotadas do Windows, confira também `%LOCALAPPDATA%\Claude-Data\<identificador-do-pacote>\claude_desktop_config.json`; o arquivo Roaming pode não ser o ativo. Identifique o pacote em execução, faça backup antes de editar e confirme o caminho do processo após reiniciar. Feche completamente e reabra o Claude. Cole `prompts/prompt_permanente.txt` nas instruções do projeto. Verifique as 14 ferramentas. Consultas podem ter permissões persistentes conforme escolha do usuário; escrita mantém autorização local obrigatória. Não conceda terminal ou arquivos sensíveis ao agente.

## Experiência visual

![Dashboard real no Claude](documentacao/evidencias/01_dashboard_claude.png)

Captura histórica do teste em 27/11/2026, para treino em 28/11; não é previsão atual. O painel inline é criado pelo recurso nativo Custom Visuals do Claude a partir dos retornos MCP. Foi demonstrado para seleção de destino, planejamento completo e proposta/resultado de agendamento. A disponibilidade depende do host e da sessão; não é um MCP App próprio nem uma interface móvel implementada. O prompt determina a apresentação, não as regras de negócio. Se o recurso estiver indisponível, preserve informações essenciais em texto.

As duas ferramentas PNG são opcionais, para exportação solicitada. O renderizador local utiliza Pillow e salva cópia em `.cartoes/`; não garante exibição inline pelo host. A demonstração PNG usa dados simulados e é identificada como tal. O anel representa probabilidade de chuva, não segurança. O agente deve transmitir dados fiéis, sem inventar gráficos ou omitir avisos. Comandos de autorização ficam copiáveis em texto.

## Ferramentas
| Grupo | Ferramentas |
|---|---|
| Conexão | verificar_conexao |
| Clima e avaliação | consultar_previsao, avaliar_atividade |
| Mobilidade e localização | calcular_rota, localizar_endereco, buscar_locais_esportivos |
| Planejamento | sugerir_alternativas, planejar_treino |
| Agenda | verificar_agenda, consultar_agenda, preparar_agendamento, agendar_treino |
| Visualização | gerar_cartao_planejamento, gerar_cartao_resposta |

## Testes
Offline, no ambiente instalado (sem usar credenciais reais):

```powershell
.\.venv\Scripts\python.exe regras.py
.\.venv\Scripts\python.exe alternativas.py
.\.venv\Scripts\python.exe planejamento.py
.\.venv\Scripts\python.exe agendamento.py --teste
.\.venv\Scripts\python.exe teste_seguranca.py
.\.venv\Scripts\python.exe teste_idempotencia.py
.\.venv\Scripts\python.exe teste_regressao_v1.py
.\.venv\Scripts\python.exe teste_cartao.py
.\.venv\Scripts\python.exe teste_cartao.py --demo
```

Depois de regularizar credenciais, `teste_api.py`, `teste_rotas.py`, `teste_geocoding.py`, `teste_places.py` e `teste_agenda.py` fazem consultas reais e podem consumir cotas. Não compartilhar respostas com identificadores pessoais. Verifique uma conversa nova no Claude: busca ambígua, confirmação, planejamento, cartão e agenda. Não criar evento real apenas para testar sem desejar isso.

## Regras e segurança
- Previsão disponível de até 24 h; treinos de 1 a 240 min; busca até 10 resultados; agenda até sete dias.
- Destino ambíguo exige confirmação, regra orientada no prompt e descrições; não é bloqueio independente do cliente.
- Agendamento: proposta identificada por SHA-256, confirmação pessoal `AUTORIZAR` no terminal, 10 min de validade, revalidação de conflito, lock da mesma proposta e tratamento de HTTP 409. Até cinco lembretes, 1–1440 min. Sem alteração/exclusão de eventos.
- Nenhuma garantia de segurança física, precisão de entrada, infraestrutura, horários de abertura, ausência de trânsito futuro ou entrega de notificação. Clima do deslocamento avaliado nos extremos. Transporte coletivo não garante modalidade específica. Agenda principal apenas. Não há monitoramento automático.
- Testes locais simulados não comprovam resistência a toda injeção de prompt, corrida entre propostas distintas, crash ou cliente comprometido.

## Status e entrega

V1.0.2: evolução de apresentação e documentação, sem mudança de contratos ou regras de negócio. Cinco APIs testadas em Windows na v1.0.0 em 26/11/2026; 55 cenários/grupos offline na v1.0.1 em Linux (incluem mocks); sete testes visuais e 14 ferramentas MCP confirmados em Windows. Em 27/11, dashboard inline real, autorização humana e compromisso persistido na agenda principal (um evento correspondente, `confirmed`); o autor confirmou visualização na agenda. O link inicial falhou e a causa não foi identificada. Lembrete de 30 min foi solicitado; persistência/entrega desse lembrete não foi verificada. A revogação integral de credenciais anteriormente compartilhadas não foi comprovada. Não há Skill própria; app responsivo é conceito futuro.

Veja `documentacao/Relatorio_tecnico.md`, `documentacao/Checklist_entrega.md` e `documentacao/Publicacao_GitHub.md`. O ZIP é a entrega acadêmica; GitHub é opcional. Prazo oficial 02/12/2026 às 23h59 pelo LMS. Não inclua segredos, backups, ambientes virtuais ou dados privados. Nenhuma licença pública foi escolhida pelo autor.
