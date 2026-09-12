---
name: commit
description: Commita as mudanças pendentes do repositório e sincroniza com o remoto (pull + push). Use quando o usuário pedir para commitar, sincronizar ou "subir" o código, ou digitar /commit.
---

# /commit — commit + sync

Fluxo para deixar o repositório commitado e sincronizado com o remoto em um único comando, sob demanda. Este é um projeto pessoal de um único dev (Pedro) trabalhando direto na branch atual — não crie branches novas automaticamente para isso.

Execute os passos na ordem. Pare e reporte claramente sempre que algo sair do esperado (conflito, rejeição de push, etc.) em vez de tentar forçar.

## Passos

1. **Ver o estado atual.** Rode `git status --short` e `git branch --show-current`.
   - Se não houver nada para commitar (working tree limpo) e nada para puxar, pule para o passo 4 (ainda vale rodar o pull, pode haver commits novos do remoto).

2. **Checar antes de adicionar tudo.** Antes de `git add -A`, olhe a lista de arquivos alterados/novos no `git status`. Se algum arquivo parecer suspeito (`.env`, chaves/credenciais, `*.pem`, `id_rsa`, tokens, `config.json` com dados que não deveriam ir pro repo, etc.), leia o conteúdo antes de decidir se ele entra no commit. Nunca commite segredos — se encontrar algo assim, avise o usuário e deixe de fora (ou adicione ao `.gitignore`) em vez de commitar direto.

3. **Commitar.**
   - `git add -A` (excluindo o que foi barrado no passo 2).
   - Se o usuário passou uma mensagem como argumento do comando, use-a. Caso contrário, gere uma mensagem curta no estilo já usado no histórico deste repo (`git log --oneline -10` para referência): prefixo em inglês (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`), descrição em português, resumindo o que de fato mudou (baseie-se em `git diff --cached`, não invente).
   - Finalize a mensagem de commit com a linha de atribuição:
     ```
     Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
     ```
   - Se não havia nada para commitar, pule este passo.

4. **Pull.** Rode `git pull --rebase`.
   - Se der conflito, pare, explique o que conflitou e peça para o usuário decidir — não resolva sozinho nem aborte/force sem confirmar.

5. **Push.** Rode `git push`.
   - Se o push for rejeitado (remoto tem commits novos que o pull não pegou, branch sem upstream, etc.), reporte o erro exato e pare. Nunca use `--force`/`--force-with-lease` aqui sem o usuário pedir explicitamente.

6. **Resumo final.** Diga em uma ou duas linhas: o que foi commitado (ou "nada a commitar"), se o pull trouxe algo novo, e se o push foi bem-sucedido.
