# Segurança

O Dá Pra Ir? é um projeto acadêmico. Use credenciais próprias, com permissões mínimas, e mantenha o servidor local em ambiente confiável. O escopo OAuth permite escrita nos calendários próprios; o mecanismo de autorização local não protege contra um agente com acesso irrestrito ao sistema de arquivos.

## Relatar problemas

Não inclua credenciais, tokens, dados de agenda, identificadores privados ou instruções de exploração em issues públicas. Se o repositório oferecer o recurso de relato privado de vulnerabilidades, utilize-o; caso contrário, contate o mantenedor por um canal privado. Descreva versão, impacto, passos mínimos e dados fictícios. Não há SLA ou garantia de correção.

## Credenciais expostas

Revogue ou rotacione imediatamente a credencial no provedor. Remover um arquivo do commit atual não elimina cópias do histórico, clones ou releases. Consulte o procedimento oficial do GitHub para remoção de dados sensíveis. Nunca envie os arquivos `.env`, `credentials.json`, `token.json`, seus backups ou registros de agenda.

## Limites conhecidos

- Confirmação de local orientada pelo cliente; a autorização de agenda exige confirmação local, mas depende da integridade do ambiente.
- O lock protege a mesma proposta, não propostas concorrentes diferentes. Interrupções abruptas e locks residuais não foram cobertos integralmente.
- Um retorno de sucesso da API não garante que um link funcione no navegador nem que lembretes sejam entregues.
- Não há auditoria externa de segurança ou verificação contínua de dependências documentada.
