# Fluxo de trabalho — desenvolvimento com IA e GitHub Issues + Projects

Adaptação pessoal de um fluxo em quatro fases (descoberta → desenvolvimento →
qualidade → operação). O acompanhamento de tarefas usa **GitHub Issues** e
**GitHub Projects**; o Claude Code lê e atualiza as issues pelo `gh` / API REST.

## Fonte única de verdade

| Assunto | Onde fica |
|---|---|
| O que construir e por quê (RF, RNF, CA) | `docs/prd.md`, `docs/specs.md` |
| Regras e decisões técnicas | `CLAUDE.md`, `docs/rules.md`, `docs/architecture.md` |
| Evidências do que existe e foi verificado | `docs/current-state.md`, `docs/test-plan.md` |
| **Tarefas, status e andamento** | **GitHub Issues + Projects** |

`docs/tasks.md` passa a ser apenas índice histórico dos itens BL. Status novo é
registrado na issue, não no arquivo, para evitar divergência.

## Fases e etiquetas

| Fase | Etiqueta | O que entra | Saída da fase |
|---|---|---|---|
| 1. Descoberta e planejamento | `fase:descoberta` | Escopo, PRD/specs, decisões técnicas, protótipos | Specs atualizadas e issues criadas com critérios de aceite |
| 2. Desenvolvimento | `fase:desenvolvimento` | Implementação a partir da issue, com apoio da IA | PR ligado à issue, testes e lint passando |
| 3. Qualidade e homologação | `fase:qualidade` | Testes de regressão, vídeo real, inspeção no navegador | Critérios de aceite verificados com evidência |
| 4. Operação | `fase:operacao` | Versão, CHANGELOG, instruções de instalação | Tag publicada (`vX.Y.Z`) |

Outras etiquetas: tipo (`enhancement`, `bug`, `documentation`) e prioridade
(`P0` = MVP, `P1` = estabilidade, `P2` = melhoria), mesmas prioridades do backlog.

Marcos (milestones) seguem o `docs/roadmap.md`: um marco por fase aprovada do
roadmap. Fases não aprovadas não recebem issues de implementação.

## Quadro do GitHub Projects

Colunas (campo **Status**):

1. **Backlog** — registrado, ainda sem critério de aceite completo.
2. **Pronto** — critérios de aceite e RF/CA vinculados; pode começar.
3. **Em andamento** — branch criada.
4. **Em revisão** — PR aberto, CI rodando.
5. **Homologação** — mesclado; aguardando verificação manual (vídeo real, navegador).
6. **Concluído** — aceite verificado e evidência registrada.

Automações nativas do Projects recomendadas: item adicionado → *Backlog*;
issue fechada ou PR mesclado → *Concluído* (mover para *Homologação* manualmente
quando a issue exigir teste manual).

## Ciclo de uma tarefa

1. **Issue** criada pelo template *Tarefa* ou *Bug*, com RF/RNF/CA e critério de aceite.
2. **Branch** `issue-<número>-<resumo-curto>` (ex.: `issue-12-ci-windows`).
3. **Commits** com mensagem convencional e referência: `feat: adiciona CI (#12)`.
4. **PR** usando o template; corpo com `Closes #12` para fechar a issue ao mesclar.
5. **CI** (`.github/workflows/ci.yml`) roda pytest e Ruff no Windows.
6. **Homologação**: quando o aceite exigir vídeo real ou navegador, registrar
   resultado em `docs/test-plan.md` e comentar na issue antes de fechá-la.

## Pontos de decisão

A IA não decide tudo sozinha. O ciclo é: **você escolhe a issue → a IA pergunta
e propõe → você aprova → a IA implementa → você revisa e mescla.**

1. **Antes de codar:** a IA comenta na issue o entendimento, as dúvidas e o
   plano (com `brainstorming`/`writing-plans`) e **aguarda aprovação explícita**.
   Sem "ok" do responsável, não há implementação.
2. **Sempre pergunta antes de:**
   - mudar escopo, critério de aceite ou requisito (RF/RNF/CA);
   - alterar algoritmo de detecção, modelo ou contrato da CLI `run.py`;
   - adicionar ou atualizar dependência;
   - baixar modelos/datasets ou rodar processamento pesado;
   - escolher entre abordagens com trade-off relevante;
   - desviar do plano aprovado.
3. **Decide sozinha**, dentro do plano aprovado: nomes, organização interna do
   código, estrutura dos testes, mensagens de log e de commit.
4. **No fim:** a IA abre o PR e para. Mesclar o PR, fechar issues com
   homologação manual e publicar versões são decisões do responsável.

## Skills do Superpowers por etapa

O plugin Superpowers (obra/superpowers) é recomendado em `.claude/settings.json`;
o código do plugin não fica no repositório. Uso por etapa da issue:

| Etapa | Skill |
|---|---|
| Entender a issue e escolher a abordagem | `brainstorming` |
| Planejar passos pequenos e verificáveis | `writing-plans` |
| Implementar | `test-driven-development`; `executing-plans` ou `subagent-driven-development` |
| Investigar bug ou teste falhando | `systematic-debugging` |
| Antes de declarar concluído | `verification-before-completion` |
| Revisão e fechamento | `requesting-code-review`, `receiving-code-review`, `finishing-a-development-branch` |

**Precedência:** `CLAUDE.md`, `docs/rules.md` e este documento valem mais que as
sugestões do plugin. Em especial: um branch por issue, integração somente por PR
no GitHub com `Closes #n` (sem merge local na `main`), sem worktrees obrigatórias
e sem processamento pesado ou downloads sem autorização. Planos e specs gerados
pelo plugin só entram no repositório se forem úteis como documentação da issue.

## Papel da IA (Claude Code)

- Ler a issue antes de implementar e confirmar o vínculo com RF/RNF/CA.
- Comentar na issue o plano curto e, ao final, comandos executados e resultados.
- Não fechar issue nem marcar aceite sem evidência; seguir `CLAUDE.md`.
- Criar issues novas para pendências encontradas, em vez de ampliar o escopo do PR.
