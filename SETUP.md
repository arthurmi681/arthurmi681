# Como ativar (5 minutos)

1. Crie um repositório **público** chamado exatamente `arthurmi681` (mesmo nome do usuário) e envie todo o conteúdo desta pasta para a branch `main`.
2. Crie um token em *Settings → Developer settings → Personal access tokens → Tokens (classic)*:
   - `read:user` (obrigatório)
   - `repo` (somente se quiser contar repositórios privados; depois mude `INCLUDE_PRIVATE` para `"true"` no workflow)
3. No repositório `arthurmi681`: *Settings → Secrets and variables → Actions → New repository secret*
   - Nome: `PROFILE_TOKEN` · Valor: o token do passo 2
4. Aba **Actions → Atualizar gráficos do perfil → Run workflow**. Em ~1 minuto a pasta `generated/` é preenchida e o perfil já mostra os gráficos reais.
5. Troque no `README.md`: `https://discord.gg/SEU_CONVITE` e `https://SEU-PORTFOLIO.com`.

Sem o secret o workflow usa o token padrão e funciona, mas sem o gráfico de contribuições.
Se o GitHub pausar o agendamento por inatividade (repositórios sem commits por 60 dias), basta rodar o workflow manualmente.

Teste local: `DEMO=1 python scripts/generate_stats.py` gera gráficos com dados fictícios só para visualizar.
Para trocar logos: coloque os .webp em `assets/originals/` e rode `python scripts/build_static.py` (precisa de Pillow).
