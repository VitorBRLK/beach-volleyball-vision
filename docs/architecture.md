# Arquitetura

## Atual

**Confirmado:** a camada Streamlit, o adaptador e uma CLI baseline em `run.py`
estão implementados. **Informado/não verificado:** o pipeline original descrito
no briefing não foi fornecido. O baseline autorizado detecta pessoa/bola, mas não
recria tracking nem interpretação esportiva.

## MVP implementado na camada de integração
```text
Navegador (127.0.0.1)
       |
Streamlit (seleção, validação, estados, resultado)
       |
Adaptador de execução (parâmetros, lock, subprocesso, logs)
       |
CLI baseline run.py (Ultralytics/OpenCV; CPU padrão)
       |
Arquivo de vídeo anotado + metadados medidos
```

## Responsabilidades
- UI: formulário, mensagens, estado e reprodução; sem inferência.
- Adaptador: comando seguro, gerenciamento do processo, resultado e exclusão mútua.
- Pipeline: permanece responsável por leitura, detecção, tracking e gravação.
- Armazenamento: arquivos locais de entrada, saída e temporários, com nomes únicos.

## Decisões e trade-offs
Adaptador via subprocesso reduz acoplamento e risco de regressão, mas requer tratamento de logs/erros e sincronização com reruns. Integração por import direto só se auditoria mostrar API interna estável e vantagens claras. Streamlit dispensa frontend separado e REST, mas exige cuidado com estado e operações longas.

**Vida do subprocesso (#20):** `app/process_guard.py` associa o `run.py` a um Job
Object do Windows com encerramento ao fechar. Se o Streamlit cair, o sistema
encerra o filho. A alternativa, fazer o filho também adquirir a trava, foi
descartada: o órfão continuaria usando CPU e a CLI teria de mudar. Usa `ctypes`,
sem nova dependência; fora do Windows não há esse vínculo.

**Entrega do resultado (#14):** `st.video` e `st.download_button` guardam o arquivo
inteiro na memória. Por isso `streamlit_app.py` declara um `st.App` com a rota
`/resultados/<nome>` (`app/media.py`), que lê do disco em blocos e aceita `Range`.
Os arquivos estáticos do Streamlit foram descartados: recusam arquivos acima de
200 MB. O módulo importa `starlette`, instalado como dependência do Streamlit.

Com `st.App`, o Streamlit não abre o navegador e, ao encerrar, espera sem prazo os
envios em andamento. `app/server.py` corrige os dois pontos no `lifespan`: abre a
interface quando o servidor está pronto, exceto com `server.headless`, e limita a
espera a 3 s. Para isso, localiza o `uvicorn.Server` pelo tratador de SIGINT, já que
o Streamlit não o expõe; uma atualização do Streamlit ou do uvicorn pode exigir ajuste.

## Evolução
Separar componentes apenas quando necessidade real surgir; futuras fases de tracking e estatísticas não justificam arquitetura distribuída agora. A estrutura de pastas sugerida no prompt não deve ser imposta ao repositório existente.

## Baseline autorizado em 11/11/2026

**Confirmado:** após autorização explícita, foi adicionado um baseline em `run.py`
que implementa o contrato já consumido por `app/runner.py`. A CLI carrega um peso
Ultralytics, seleciona classes de pessoa/bola, processa o vídeo quadro a quadro e
publica a saída somente depois de concluir um MP4 temporário válido.

```text
Streamlit -> app/runner.py -> subprocesso run.py
                              |-> Ultralytics / PyTorch CPU
                              |-> OpenCV VideoCapture/VideoWriter
                              `-> MP4 anotado
```

**Confirmado:** a UI continua sem chamar inferência diretamente. O peso padrão
`models/yolov8n.pt` é local, ignorado pelo Git e copiado para a área controlada de
sessão antes de o adaptador executar a CLI.

**Fora de escopo:** tracking, identidade de atletas, interpretação de ações,
rallies, placar e estatísticas.
