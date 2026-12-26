# Roadmap incremental

## Fase 1 — MVP web (escopo atual)
Auditoria do código, documentação, adaptador, Streamlit local, seleção de vídeo/modelo, CPU, estados/erros, saída reproduzível e controle de concorrência. Marco: critérios CA-001 a CA-008 validados.

**Status do marco (18/12/2026, v0.1.0):** CA-001–004 e CA-008 **confirmados**.
CA-005 é **parcial**: o download é íntegro, mas a reprodução no navegador falha
(#15). CA-006 está **confirmado, com exceção** para queda do Streamlit (#20).
CA-007 está **confirmado no baseline**, porque o pipeline original não foi
recuperado (#8). Por decisão do responsável, a v0.1.0 é publicada com essas
limitações conhecidas.

**Atualização (18/12/2026, #15):** com a saída H.264, a reprodução no Chrome foi
**confirmada**, e o CA-005 passa a **confirmado** na `main` (ainda sem versão
publicada). O tamanho da saída fica na #24.

**Atualização (24/12/2026, #20):** a exceção do CA-006 foi corrigida no Windows e
**confirmada** com processos reais, sem inferência.

## Fase 2 — Qualidade das detecções (hipótese futura)
Avaliar falhas de YOLO em bola pequena; comparar modelos especializados; melhorar rastreamento/oclusões e persistência de IDs. Requer vídeos rotulados e métricas antes de escolher solução.

## Fase 3 — Interpretação esportiva (hipótese futura)
Calibrar quadra, classificar equipes, identificar rallies e ações (saque, recepção, levantamento, ataque, bloqueio). Exige critérios de avaliação e validação manual.

## Fase 4 — Estatísticas (hipótese futura)
Definir eventos confiáveis, métricas, armazenamento e relatórios; somente após qualidade suficiente da interpretação esportiva.

**As fases 2–4 não estão aprovadas para implementação no MVP.**
