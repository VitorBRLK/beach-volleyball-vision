# Backlog técnico

> **Índice histórico.** A partir de 05/12/2026 o acompanhamento de tarefas e
> status é feito em GitHub Issues + Projects (ver `docs/workflow.md`). Os IDs
> BL continuam válidos como referência nas issues; status novo não é mais
> atualizado nesta tabela.

Prioridades: P0 = MVP, P1 = estabilidade, P2 = melhoria. O estado
**confirmado** abaixo significa evidência por inspeção; a execução permanece
**informado/não verificado** onde Python, CLI ou vídeo real são necessários.
Critérios CA referem-se a `prd.md`.

| ID | Título | Pri. | Dependência | Arquivos previstos | Aceite / teste | Estado |
|---|---|---|---|---|---|---|
| BL-001 | Auditar pipeline | P0 | — | run.py, docs/current-state.md | Evidências e CLI documentadas; inspeção | **confirmado**: pipeline original ausente; baseline autorizado auditado |
| BL-002 | Validar Windows | P0 | BL-001 | README.md | Dependências, CPU, codec verificados; smoke | Dependências, smoke sintético e vídeo real em CPU **confirmado** (#2); codec no navegador **informado/não verificado** (#3) |
| BL-003 | Adaptador de execução | P0 | BL-001 | app/runner.py | CA-003, CA-007; unitários com mocks | Código, testes e CLI baseline **confirmado** |
| BL-004 | Base Streamlit | P0 | BL-002 | app/web.py | CA-001; smoke manual | **confirmado**: servidor local e HTTP 200 |
| BL-005 | Seleção e validação | P0 | BL-004 | app/web.py | CA-002; arquivos inválidos | Código e testes unitários **confirmado** |
| BL-006 | Iniciar execução | P0 | BL-003, BL-005 | app/web.py | CA-003; integração | Integração baseline sintética **confirmado**; vídeo real **planejado** |
| BL-007 | Estado e erros | P0 | BL-006 | app/web.py | CA-004; mocks de falha | Código e mocks de falha **confirmado** |
| BL-008 | Reproduzir saída | P0 | BL-006 | app/web.py | CA-005; navegador/codec | Saída H.264 reproduzida no Chrome **confirmado** (#15); aviso para fallback mp4v (#3); tamanho pendente (#24) |
| BL-009 | Acesso à saída | P0 | BL-006 | app/web.py | CA-005; arquivo íntegro | Código, teste automatizado de bytes e SHA-256 do download real **confirmado** (#4) |
| BL-010 | Controle de concorrência | P0 | BL-003 | app/runner.py | CA-006; dupla tentativa | Testes com processos reais e correção da mensagem no Windows **confirmado** (#5); processo órfão após queda corrigido no Windows, **confirmado** (#20) |
| BL-011 | Configurar YOLO | P0 | BL-003 | app/web.py | Modelo válido/inválido; testes | Upload, peso padrão, classes e inferência sintética **confirmado** |
| BL-012 | Métricas reais de execução | P1 | BL-003 | app/runner.py | Tempo medido; testes | Medição em código e valor real (197,48 s) **confirmado** (#2) |
| BL-013 | Vídeos reais e regressão | P1 | BL-006–011 | tests/, docs/test-plan.md | CA-003–008; relatório | Primeiro vídeo real **confirmado** em `docs/test-plan.md` (#2); regressão automatizada com vídeo real **planejado** |
| BL-014 | Metadados de vídeo | P2 | BL-005 | app/web.py | Dados extraídos, sem inventar | **planejado** |
| BL-015 | Organização de arquivos | P1 | BL-003 | data/, app/runner.py | Isolamento e limpeza; testes | Código e teste de contenção **confirmado** |
| BL-016 | Modernizar dashboard Streamlit | P0 | BL-004–011 | app/web.py, .streamlit/config.toml, tests/test_web.py | RF-001–010, RNF-002/004/005/008, CA-001/002/004/005/008; smoke, UI, pytest e Ruff | Tema escuro, fluxo responsivo e estados reais **confirmado**; inspeção no Chrome em desktop e a 375 px **confirmada** pelo responsável (#3) |
| BL-017 | Baseline YOLO autorizado | P0 | BL-003, BL-006, BL-011 | run.py, requirements.txt, app/web.py, tests/test_pipeline_cli.py | RF-003–005, RNF-002/003/005/006/008, CA-003/007/008; unitários, lint e smoke sintético | CLI, modelo padrão local, 21 testes, lint e inferência sintética em CPU **confirmado**; vídeo real **planejado** |

## Definição de pronto
Alteração mínima revisada; requisitos atendidos; testes pertinentes executados ou bloqueios registrados; CLI preservada; documentação atualizada. Não marcar como concluído por existência de código apenas.
