<p align="center">
  <img src="assets/banner.svg" alt="Dá Pra Ir? — Seu treino começa antes de sair de casa" width="100%">
</p>

<p align="center"><b>Clima, mobilidade e agenda em uma única decisão.</b></p>
<p align="center">
  <a href="Apresentacao_DaPraIr.pdf">Apresentação</a> ·
  <a href="#demonstração">Demonstração</a> ·
  <a href="#instalação-windows-powershell">Instalação</a> ·
  <a href="documentacao/Relatorio_tecnico.md">Relatório técnico</a>
</p>

# Dá Pra Ir? — v1.0.2

**Servidor MCP local em Python para planejar atividades físicas com dados reais, diretamente no Claude Desktop.**

Antes de sair para treinar, normalmente é preciso consultar a previsão, avaliar como chegar ao local e conferir a agenda. O Dá Pra Ir? reúne essas informações e ajuda a decidir se vale manter ou adaptar o plano, sem retirar do usuário o controle das decisões importantes.

| 14 ferramentas MCP | 5 APIs integradas | 55 cenários/grupos offline | 7 testes visuais no Windows |
| :---: | :---: | :---: | :---: |

Projeto acadêmico **Meu conector, minha vida** · Native Visual Experience.

## Demonstração

> **“Dá pra ir correr amanhã às 8h no Parque da Aclimação?”**

O painel abaixo foi efetivamente exibido no Claude. A classificação desfavorável é preservada: a interface não mascara riscos para recomendar um treino.

<p align="center"><img src="documentacao/evidencias/01_dashboard_claude.png" width="720" alt="Dashboard histórico: classificação desfavorável, chuva de 60% na ida, 45% no treino e 65% na volta"></p>

<p align="center"><img src="documentacao/evidencias/02_graficos_claude.png" width="48%" alt="Gráficos de temperatura e chuva por intervalo"> <img src="documentacao/evidencias/03_jornada_claude.png" width="48%" alt="Linha do tempo, agenda, alternativas e limitações"></p>

*Capturas históricas de 27/11/2026 para o plano de 28/11/2026. Não representam condições atuais. Os valores não foram comparados campo a campo com todos os retornos brutos.*

O planejamento reúne ida, treino e volta. A interface se adapta às consultas de clima, rotas, locais, agenda e confirmações. O resultado completo é apresentado preferencialmente **dentro da conversa**, mediante Custom Visuals do host. PNG é uma exportação opcional, não um requisito para visualizar o plano.

## Arquitetura

```mermaid
flowchart TD
    U[Usuário] --> C[Claude Desktop]
    C -->|MCP stdio| S[Servidor Python / MCPServer]
    S --> P[Planejamento e regras experimentais]
    S --> M[Weather / Routes / Geocoding / Places]
    S --> A[Google Calendar / OAuth 2.0]
    S --> G[Exportação PNG opcional / Pillow]
    S -->|Dados estruturados| C
    C --> V[Custom Visuals inline]
    U -->|AUTORIZAR no terminal| H[Autorização local]
    H -->|Proposta autorizada| S
```

O servidor consulta e calcula; o Claude organiza e apresenta. A interface nativa depende da disponibilidade do recurso no host. Não há aplicação móvel nem MCP App próprio implementado.

| Integração | Responsabilidade |
|---|---|
| Google Weather | Previsão por intervalo |
| Google Routes | Distância e duração estimadas |
| Google Geocoding v4 | Coordenadas de endereços |
| Google Places (New) | Busca de locais esportivos |
| Google Calendar | Disponibilidade e agendamento autorizado |

## Autonomia com controle

- **Consultar:** leituras previamente permitidas, sem repetir confirmações desnecessárias.
- **Confirmar:** destino ambíguo depende de escolha explícita; controle orientado pelo prompt e pelas descrições, não um bloqueio independente do cliente.
- **Autorizar:** escrita na agenda exige proposta, confirmação pessoal no terminal, autorização de dez minutos e nova checagem de conflitos.

<p align="center"><img src="documentacao/evidencias/04_resultado_agendamento.png" width="660" alt="Painel de agendamento confirmado, cenário histórico distinto do treino das 8h"></p>

No teste de um segundo plano, o compromisso foi confirmado por consulta independente à API. O link inicialmente falhou; a causa não foi identificada. A persistência e entrega do último lembrete de 30 minutos não foram revalidadas.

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

O script inicia o consentimento no navegador, salva `token.json` e consulta eventos sem criar nenhum. Escopo: `https://www.googleapis.com/auth/calendar.events.owned`. O módulo de produção espera o token já criado. Não envie `.env`, `credentials.json`, `token.json`, `.agendamentos/` ou `.cartoes/`. A rotação de credenciais comprometidas é responsabilidade do titular.

## Claude Desktop

Configure `claude_desktop_config.json` (Windows: `%APPDATA%\Claude\claude_desktop_config.json`, ou configurações de desenvolvedor do aplicativo). Preserve outros servidores. Exemplo, substituindo ambos os caminhos pelos reais:

```json
{"mcpServers":{"daprair":{"command":"C:\\CAMINHO\\smart-gym-planner\\.venv\\Scripts\\python.exe","args":["C:\\CAMINHO\\smart-gym-planner\\daprair.py"]}}}
```

Em instalações empacotadas do Windows, confira também `%LOCALAPPDATA%\Claude-Data\<identificador-do-pacote>\claude_desktop_config.json`; o arquivo Roaming pode não ser o ativo. Identifique o pacote em execução, faça backup antes de editar e confirme o caminho do processo após reiniciar. Feche completamente e reabra o Claude. Cole `prompts/prompt_permanente.txt` nas instruções do projeto. Verifique as 14 ferramentas. Consultas podem ter permissões persistentes conforme escolha do usuário; escrita mantém autorização local obrigatória. Não conceda terminal ou arquivos sensíveis ao agente.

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

Com credenciais próprias, `teste_api.py`, `teste_rotas.py`, `teste_geocoding.py`, `teste_places.py` e `teste_agenda.py` fazem consultas reais e podem consumir cotas. Não compartilhar respostas com identificadores pessoais. Verifique uma conversa nova no Claude: busca ambígua, confirmação, planejamento, painel e agenda. Não crie evento real apenas para testar sem desejar isso.

## Regras e segurança

- Previsão disponível de até 24 h; treinos de 1 a 240 min; busca até 10 resultados; agenda até sete dias.
- Destino ambíguo exige confirmação, regra orientada no prompt e descrições; não é bloqueio independente do cliente.
- Agendamento: proposta identificada por SHA-256, confirmação pessoal `AUTORIZAR` no terminal, 10 min de validade, revalidação de conflito, lock da mesma proposta e tratamento de HTTP 409. Até cinco lembretes, 1–1440 min. Sem alteração/exclusão de eventos.
- Nenhuma garantia de segurança física, precisão de entrada, infraestrutura, horários de abertura, condições de trânsito ou entrega de notificação. Clima do deslocamento avaliado nos extremos. Transporte coletivo não garante modalidade específica. Agenda principal apenas. Não há monitoramento automático.
- Testes locais simulados não comprovam resistência a toda injeção de prompt, corrida entre propostas distintas, crash ou cliente comprometido.

## Conteúdo

- `daprair.py`: registro MCPServer via stdio; 12 ferramentas originais e 2 renderizadores visuais.
- `regras.py`, `alternativas.py`, `planejamento.py`: regras e planejamento.
- `agenda.py`, `agendamento.py`: OAuth, disponibilidade, propostas e agendamento autorizado.
- `cartao.py`, `versao.py`: renderização local e versão.
- `requirements.txt`: 57 versões do ambiente Windows validado + Pillow 12.3.0.
- [Prompts e exemplos](prompts/): instruções permanentes e exemplos históricos.
- [Documentação](documentacao/): relatório, evidências resumidas e demonstração visual.
- [Apresentação acadêmica](Apresentacao_DaPraIr.pdf): panfleto de sete páginas.

## Status e validação

V1.0.2: evolução de apresentação e documentação, sem mudança de contratos ou regras de negócio. Cinco APIs testadas em Windows na v1.0.0 em 26/11/2026; 55 cenários/grupos offline na v1.0.2 em Linux (incluem mocks; regressão reexecutada na cópia da distribuição em 27/11/2026); sete testes visuais e 14 ferramentas MCP confirmados em Windows. Em 27/11, dashboard inline real, autorização humana e compromisso persistido na agenda principal (um evento correspondente, `confirmed`); o autor confirmou visualização na agenda. O link inicial falhou e a causa não foi identificada. Lembrete de 30 min foi solicitado; persistência/entrega desse lembrete não foi verificada. Não há Skill própria; app responsivo é conceito futuro.

Veja [relatório técnico](documentacao/Relatorio_tecnico.md), [checklist de entrega](documentacao/Checklist_entrega.md), [resultados dos testes](documentacao/Resultados_testes.txt) e [changelog](CHANGELOG.md). O ZIP acadêmico é uma distribuição separada do acabamento de portfólio.

## Segurança e contribuição

Leia [SECURITY.md](SECURITY.md) antes de reportar falhas. Não publique credenciais, links de eventos pessoais ou logs brutos em issues. A versão é um projeto acadêmico; não constitui garantia de segurança física nem serviço de produção. Nenhuma licença de reutilização foi definida.

---

**Menos atrito. Mais movimento.**
