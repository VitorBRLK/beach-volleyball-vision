# Plano de testes

## Estratégia
pytest e `unittest.mock`; execução rápida sem modelos grandes por padrão. Separar unitários, integração, regressão e testes manuais. Registrar ambiente, comando, data, resultado e limitações.

## Casos prioritários
| Caso | Tipo | Esperado |
|---|---|---|
| Caminho ausente, traversal, extensão/conteúdo inválidos | Unitário/segurança | Rejeição sem executar |
| Modelo ausente, device inválido | Unitário | Mensagem clara |
| Construção de argumentos com espaços Windows | Unitário | Lista segura, sem shell |
| Transições idle/running/completed/failed | Unitário | Estados coerentes |
| Processo retorna erro ou não cria saída | Unitário/integração | `failed` e log |
| Segunda execução simultânea | Concorrência | Bloqueada |
| Falta de espaço e falha de escrita | Falha | Sem falso sucesso |
| UI → adaptador → CLI | Integração | Parâmetros corretos |
| Geração e acesso ao vídeo | Integração | Arquivo íntegro |
| CLI, caixas, IDs e bola | Regressão | Sem mudança indevida |
| Navegador Windows, CPU, codec, RAM | Manual | Uso viável, métricas registradas |
| Encerramento inesperado | Manual/integração | Sem lock/processo órfão |

## Dados de teste
Vídeo curto autorizado e arquivo inválido pequeno; modelos locais existentes. Não baixar datasets ou processar vídeo grande automaticamente.

## Registro de execução
| Data | Ambiente | Comando/caso | Resultado | Evidência/bloqueio |
|---|---|---|---|---|
| 08/11/2026 | Windows / PowerShell | `Get-ChildItem -Force`; `rg --files` | **confirmado** | Somente documentação existia antes da implementação; `run.py` ausente |
| 08/11/2026 | Windows / PowerShell | `python --version` | **informado/não verificado** | Comando `python` não reconhecido |
| 08/11/2026 | Windows / PowerShell | `py --version` | **informado/não verificado** | Launcher respondeu `No installed Python found!` |
| 08/11/2026 | Windows / PowerShell | `py -m pytest -q` | **informado/não verificado** | Comando executado, mas não iniciou: `No installed Python found!` |
| 08/11/2026 | Windows / PowerShell | `py -m ruff check .` | **informado/não verificado** | Comando executado, mas não iniciou: `No installed Python found!` |
| 08/11/2026 | Windows / navegador | Smoke Streamlit e vídeo real | **planejado** | Bloqueado por `run.py`, modelo e vídeo autorizado ausentes |
| 08/11/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q` | **confirmado** | `11 passed in 0.30s` |
| 08/11/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m ruff check .` | **confirmado** | `All checks passed!` |
| 08/11/2026 | Windows / Python 3.13.17 | Importar Streamlit/OpenCV/pytest | **confirmado** | Streamlit 1.67.0; OpenCV 5.0.0; pytest 9.2.0 |
| 08/11/2026 | Windows / Streamlit 1.67.0 | `streamlit run streamlit_app.py` | **confirmado** | Servidor em `127.0.0.1:8501`; requisição HTTP retornou 200 |
| 10/11/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q` | **confirmado** | `15 passed in 3.96s`; inclui smoke do dashboard e mocks de sucesso/falha da UI |
| 10/11/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m ruff check .` | **confirmado** | `All checks passed!` |
| 10/11/2026 | Windows / Streamlit 1.67.0 | `streamlit run streamlit_app.py --server.headless=true --server.port=8511` + HTTP local | **confirmado** | Resposta `HTTP 200` em `127.0.0.1:8511`; processo encerrado após o smoke |
| 10/11/2026 | Navegador | Inspeção visual desktop e viewport estreita | **informado/não verificado** | Nenhuma instância de navegador estava disponível na sessão |
| 11/11/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pip install ultralytics` | **confirmado** | Ultralytics 8.4.211 e PyTorch 2.15.0+cpu instalados; CUDA indisponível |
| 11/11/2026 | Windows / modelo local | Carregar `models/yolov8n.pt` | **confirmado** | Peso com 6.549.796 bytes; classes `person` e `sports ball` verificadas |
| 11/11/2026 | Windows / smoke sintético | Primeira tentativa com temporário em `data/` | **informado/não verificado** | Comando de teste não iniciou a CLI porque `data/` não existia; comando corrigido |
| 11/11/2026 | Windows / CPU | `run.py` com vídeo sintético de dois quadros | **confirmado** | Retorno 0; saída MP4 de 2.540 bytes legível pelo OpenCV |
| 11/11/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q` | **confirmado** | Execução final: `21 passed in 6.55s` |
| 11/11/2026 | Windows / Ruff 0.17.4 | `.venv\Scripts\python.exe -m ruff check .` | **confirmado** | `All checks passed!` |
| 11/11/2026 | Vídeo real do usuário | Fluxo Streamlit completo | **planejado** | Aguardando seleção e início explícito pelo usuário; precisão e tempo ainda não medidos |
| 05/12/2026 | Linux / Python 3.13.18 (sem Ultralytics) | `python -m pytest -q` | **confirmado** | `21 passed in 0.86s` |
| 05/12/2026 | Linux / Ruff 0.17.4 | `python -m ruff check .` | **confirmado** | `All checks passed!` |
| 17/12/2026 | Windows 10 / i5-8400 / 16 GB | `winget install Python.Python.3.13 --version 3.13.17`; `py -m venv .venv`; `pip install -r requirements-dev.txt` | **confirmado** | Checkout sem `.venv`, `models/` e `data/`; Python 3.13.17, Streamlit 1.67.0, OpenCV 5.0.0, Ultralytics 8.4.211, pytest 9.2.0, Ruff 0.17.4; PyTorch **2.16.0+cpu** (não fixado em `requirements.txt`; antes 2.15.0+cpu); CUDA `False` (#2) |
| 17/12/2026 | Windows / modelo local | Comando do README para `models/yolov8n.pt` | **confirmado** | 6.549.796 bytes; SHA-256 igual ao de `docs/current-state.md`; ignorado pelo Git (#2) |
| 17/12/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q`; `-m ruff check .` | **confirmado** | `21 passed in 1.49s`; `All checks passed!` (#2) |
| 17/12/2026 | Windows / Streamlit 1.67.0 | `streamlit run streamlit_app.py --server.headless=true --server.port=8501` | **confirmado** | HTTP 200; escuta somente em `127.0.0.1:8501`; processo encerrado ao final (#2) |
| 17/12/2026 | Vídeo real autorizado (1920x1080, 30 fps, H.264, 55.289.638 bytes, 2.831 quadros legíveis) | Fluxo Streamlit completo, CPU, modelo padrão | **confirmado** | Estado concluído; "Tempo medido: 197.48 s" (≈14,3 quadros/s); saída MP4 de 363.941.474 bytes, 1920x1080, 30 fps, FMP4, 2.831 quadros legíveis (1:1 com a entrada); entrada temporária removida; sem `.partial.mp4`; trava liberada (#2) |
| 17/12/2026 | Windows / amostragem PowerShell a cada 2 s | RAM e CPU durante o fluxo real | **confirmado** | Pico de RAM (soma dos processos Python) 690,5 MB durante a execução e 842,8 MB após exibir o resultado; CPU total média 90,3%, máximo 100% (#2) |
| 17/12/2026 | Vídeo real / inspeção de 6 quadros da saída | Precisão qualitativa pessoa/bola | **confirmado** (qualitativo) | Atletas em primeiro plano detectadas em todos os quadros amostrados; público ao fundo também recebe caixas; bolas paradas na areia não detectadas; uma única bola no ar detectada (confiança 0,27). Sem métrica numérica (#2) |
| 17/12/2026 | Navegador do usuário | Player e download do resultado real | **informado/não verificado** | Relato do usuário: player não exibiu o vídeo (saída mp4v/FMP4); botão de download funcionou. Verificação formal nas issues #3 e #4 |
| 17/12/2026 | Windows / Python 3.13.17 | `pytest tests/test_validation.py tests/test_web.py` antes da implementação | **confirmado** | Testes novos falharam pelo motivo esperado: `read_video_codec` inexistente e aviso ausente (#3) |
| 17/12/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q`; `-m ruff check .` | **confirmado** | `27 passed`; `All checks passed!`. Inclui leitura real do FourCC de um vídeo mp4v e renderização do resultado via `AppTest` (#3) |
| 17/12/2026 | Windows / CPU / vídeo real | Segunda execução pela UI com o mesmo vídeo | **confirmado** | Concluída; saída de 363.941.474 bytes (mesmo tamanho da #2); entrada temporária removida (#3) |
| 17/12/2026 | Chrome (versão não informada), desktop | Inspeção visual pelo responsável | **confirmado** (relato do responsável) | Seções 1–3 legíveis; CTA desabilitado sem upload; foco visível com Tab; aviso de codec FMP4 antes do player; player não reproduz; download funciona (#3) |
| 17/12/2026 | Chrome, modo responsivo 375 px | Inspeção visual pelo responsável | **confirmado** (relato do responsável) | Nenhum problema de layout: sem rolagem horizontal nem elementos cortados (#3) |
| 17/12/2026 | Windows / PowerShell | `Get-FileHash -Algorithm SHA256` no download da #2 (`Downloads\resultado_4fe6….mp4`) e na saída da #3 (`data\outputs\resultado_185e….mp4`) | **confirmado** | Ambos com 363.941.474 bytes e SHA-256 `3085A30F57384EFB4EBEEB9B763BF03FF1EC806C8A5B1C0AA681C3DFA217CC38`. Evidência indireta: a saída original `4fe6…` foi apagada antes da comparação (#4) |
| 17/12/2026 | Windows / Python 3.13.17 | `pytest tests/test_web.py -k download` com alteração temporária em `app/web.py` (entregar 1 byte a menos) | **confirmado** | Teste falhou (`size 921 != 922`); a alteração foi desfeita e não entrou no commit (#4) |
| 17/12/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q`; `-m ruff check .` | **confirmado** | `28 passed`; `All checks passed!`. O teste novo confere SHA-256, tamanho, `file_name` e `mime` dos bytes entregues ao `st.download_button` (#4) |
| 18/12/2026 | Windows / Python 3.13.17 | `pytest tests/test_execution_lock.py -v` antes da correção | **confirmado** | 3 de 4 falharam: a segunda tentativa levantava `PermissionError` em `handle.read(1)` (`app/runner.py:62`) em vez de `ConcurrentExecutionError`; o runner devolvia "Não foi possível iniciar o pipeline." Liberação após `kill` passou (#5) |
| 18/12/2026 | Windows / Python 3.13.17 | Mesmo comando após a correção | **confirmado** | `4 passed`: segundo processo bloqueado (código 3), bloqueio no próprio processo, trava readquirida em até 5 s após `kill` do detentor, runner rejeita com "andamento" sem chamar `subprocess.run` (#5) |
| 18/12/2026 | Windows / Python 3.13.17 | Mutação temporária: `msvcrt.locking` substituído por `pass` | **confirmado** | `4 failed`; mutação desfeita, fora do commit (#5) |
| 18/12/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q`; `-m ruff check .` | **confirmado** | `32 passed`; `All checks passed!` (#5) |
| 18/12/2026 | Windows / diagnóstico fora do repositório | `run.py` falso (dorme 30 s) executado via `PipelineRunner`; processo pai morto com `kill` | **confirmado** | Filho continuou vivo após a morte do pai e a trava ficou livre enquanto ele rodava; filho encerrado pelo PID ao final. Lacuna registrada na #20 (#5) |
| 18/12/2026 | Windows 10 / clone limpo de `main` (`6611a09`) | `py -3.13 -m venv .venv`; `.\.venv\Scripts\Activate.ps1` num PowerShell com a política padrão | **confirmado** | A política efetiva era `Restricted` e o `Activate.ps1` foi bloqueado ("a execução de scripts foi desabilitada"); README corrigido para chamar `.\.venv\Scripts\python.exe` diretamente (#9) |
| 18/12/2026 | Windows 10 / clone limpo | `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt` | **confirmado** | Retorno 0; Streamlit 1.67.0, OpenCV 5.0.0, Ultralytics 8.4.211, PyTorch 2.16.0+cpu. O cache local do pip pode ter sido reaproveitado (#9) |
| 18/12/2026 | Windows 10 / clone limpo | `models/yolov8n.pt` copiado do repositório local; `pytest -q`; `ruff check .` | **confirmado** | SHA-256 igual ao registrado; `32 passed`; `All checks passed!` (#9) |
| 18/12/2026 | Windows 10 / clone limpo | `streamlit run streamlit_app.py --server.headless=true --server.port=8502` + HTTP | **confirmado** | HTTP 200; escuta só em `127.0.0.1`; processo encerrado e clone apagado ao final (#9) |
| 18/12/2026 | Windows / Python 3.13.17 | `pytest tests/test_pipeline_cli.py` antes da implementação | **confirmado** | 4 testes novos falharam pelo motivo esperado: só mp4v era pedido e `_open_writer` não existia (#15) |
| 18/12/2026 | Windows / Python 3.13.17 | `.venv\Scripts\python.exe -m pytest -q`; `-m ruff check .` | **confirmado** | `36 passed`; `All checks passed!`. Inclui gravação real com `_open_writer` e leitura do codec (#15) |
| 18/12/2026 | Windows / CPU / vídeo real | Fluxo pela UI com o mesmo vídeo, saída H.264 | **confirmado** | "Tempo medido: 181.31 s"; saída `h264` de 709.819.943 bytes, 1920x1080, 30 fps, 2.831 quadros legíveis; anotações iguais nos quadros conferidos; sem temporários restantes; Streamlit com 1.492 MB após exibir (#15) |
| 18/12/2026 | Chrome (relato do responsável) | Resultado H.264 | **confirmado** (relato) | Vídeo toca normalmente; aviso de codec não aparece; download funciona (#15) |
| 18/12/2026 | Windows / regravação sem inferência | 300 quadros reais em mp4v, H.264 (MSMF, qualidade 25/50/75), FFmpeg `avc1`, VP8, VP9, AV1 | **confirmado** | MB/s de vídeo: mp4v 3,55; H.264 7,53 (qualidade ignorada); FFmpeg `avc1` não abre; VP8 5,01 e VP9 4,55, ambos muito lentos; AV1 não concluiu em >10 min e foi interrompido. Arquivos de teste apagados (#15, #24) |
| 24/12/2026 | Windows / `.venv` | `pytest tests/test_process_guard.py` antes da correção, com o comportamento antigo | **confirmado** | `2 failed, 1 passed`: filho continuou vivo após a morte do pai (#20) |
| 24/12/2026 | Windows / `.venv` | `pytest -q -p no:cacheprovider`, em duas partes paralelas; `ruff check .`; `run.py --help` | **confirmado** | `3 passed` + `41 passed` (44); `All checks passed!`; CLI com os mesmos argumentos (#20) |
| 24/12/2026 | Windows / interface e vídeo real | Encerrar o Streamlit à força durante um processamento | **planejado** | Não executado; aguarda homologação do responsável (#20) |
| 26/12/2026 | Windows / Streamlit 1.67.0 / Chrome headless | Protótipo fora do repositório, saídas sintéticas de 364 e 710 MB | **confirmado** | Pico de RAM: 1.509 e 2.863 MB no modo antigo; 68 e 67 MB com rota própria (#14) |
| 26/12/2026 | Windows / `.venv` | `pytest tests/test_media.py tests/test_web.py` antes da implementação | **confirmado** | Falhou na coleta: `app.media` inexistente (#14) |
| 26/12/2026 | Windows / `.venv` | `pytest -q -p no:cacheprovider`, em duas partes paralelas; `ruff check .` | **confirmado** | `21 passed` + `35 passed` (56); `All checks passed!`. Inclui `Range`, SHA-256 do download e nomes inválidos por HTTP real (#14) |
| 26/12/2026 | Windows / interface real / Chrome headless | Upload, processamento em CPU e exibição de vídeo sintético; saída completada até 710 MB | **confirmado** | Pico de 90 MB; vídeo reproduzível; download completo via HTTP; escuta só em `127.0.0.1`; saída de teste apagada (#14) |
| 26/12/2026 | Windows / processo real do Streamlit | `pytest tests/test_server.py` antes da correção | **confirmado** | `2 failed, 1 passed`: navegador não abria; servidor ativo 10 s após CTRL_BREAK com cliente parado (#14) |
| 26/12/2026 | Windows / `.venv` | `pytest -q -p no:cacheprovider`, em três partes paralelas; `ruff check .` | **confirmado** | `3 passed` + `21 passed` + `35 passed` (59); `All checks passed!` (#14) |
| 26/12/2026 | Interface com vídeo real | Reprodução e clique em "Baixar vídeo anotado" | **planejado** | Não executado; aguarda homologação do responsável (#14) |
