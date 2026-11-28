# Publicação segura no GitHub

Use somente uma nova pasta extraída deste ZIP sanitizado. Não use a pasta original nem copie seu histórico Git; não inclua `.env`, credenciais OAuth, tokens e backups, `.venv`, `.cartoes`, `.agendamentos`, logs ou capturas privadas. Confirme as regras da instituição sobre publicar antes da avaliação. Sugestão de repositório: `da-pra-ir-mcp`; descrição: “Servidor MCP local em Python para planejamento esportivo com clima, mobilidade, agenda e dashboards no Claude.” Comece privado; torne público após revisão e decisão do autor. Nenhuma licença foi atribuída: escolha conscientemente antes de oferecer direitos de reutilização.

## Procedimento (PowerShell, Git instalado)
Na raiz limpa do pacote (README e daprair.py no mesmo diretório):

```powershell
git init -b main
git status --short --untracked-files=all
git add .
git diff --cached --name-only
git diff --cached --check
```

Revise TODAS as entradas e conteúdo antes de publicar. `.gitignore` não remove arquivos já rastreados nem garante proteção contra todos os segredos. Se houver algo privado, não faça commit; remova da área de stage e da cópia de publicação. Não exponha a saída de uma busca de segredos. Reforce a rotação de chaves e revogação OAuth compartilhados anteriormente.

Crie no GitHub um repositório privado vazio (sem README inicial) e copie sua URL HTTPS. Depois da revisão:

```powershell
git commit -m "Release v1.0.2 - Native Visual Experience"
git remote add origin https://github.com/SEU_USUARIO/da-pra-ir-mcp.git
git push -u origin main
git tag v1.0.2
git push origin v1.0.2
```

Substitua SEU_USUARIO pelo usuário real. Autentique pelo método indicado pelo GitHub; não insira tokens no README ou na URL. Se necessário, configure nome/e-mail de commit com identidade pública ou e-mail noreply. Confira a listagem no GitHub e mantenha o ZIP para o LMS. Só torne público se autorizado e após verificar a ausência de dados privados. Nenhum repositório foi criado automaticamente.
