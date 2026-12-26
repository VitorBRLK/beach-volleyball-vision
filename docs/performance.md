# Estratégia de desempenho

## Hardware-alvo
**Confirmado (17/12/2026, decisão do responsável na issue #2):** Windows 10 Pro 19045; Intel Core i5-8400 @ 2,80 GHz; 16 GB RAM; cerca de 130 GB livres em C:; sem CUDA disponível. CPU é o padrão. A referência anterior a um Intel Core i3 (informada, não verificada) foi substituída por esta máquina.

## Linha de base medida — 17/12/2026 (#2)
| Item | Valor | Status |
|---|---|---|
| Versões | Python 3.13.17; PyTorch 2.16.0+cpu; OpenCV 5.0.0; Ultralytics 8.4.211; Streamlit 1.67.0 | **confirmado** |
| Modelo | `models/yolov8n.pt`, classes `person` e `sports ball`, `--device cpu` | **confirmado** |
| Entrada | 1920x1080, 30 fps, H.264, 94,4 s, 2.831 quadros legíveis, 55.289.638 bytes | **confirmado** |
| Tempo total (UI, inclui carregar modelo) | 197,48 s ≈ 14,3 quadros/s ≈ 2,1× a duração do vídeo | **confirmado** |
| Tempo de carregamento do modelo | não medido separadamente | **informado/não verificado** |
| Saída | 363.941.474 bytes (≈ 6,6× a entrada), codec mp4v/FMP4 | **confirmado** |
| RAM | pico 690,5 MB durante a execução; 842,8 MB após exibir o resultado (soma dos processos Python) | **confirmado** |
| CPU | média 90,3%, máximo 100% (CPU total da máquina) | **confirmado** |

Medição única, com um vídeo. Não generalizar para outras resoluções ou durações sem repetir.

## Saída H.264 — 18/12/2026 (#15)
| Item | Valor | Status |
|---|---|---|
| Tempo total (UI), mesmo vídeo e configuração | 181,31 s (antes, 197,48 s com mp4v) | **confirmado** |
| Saída | 709.819.943 bytes (≈12,8× a entrada), codec `h264` via Media Foundation, 2.831 quadros | **confirmado** |
| RAM do Streamlit após exibir o resultado | 1.492 MB | **confirmado** |

Regravação de 300 quadros reais 1080p30, sem inferência, em MB por segundo de
vídeo: mp4v 3,55; H.264 (MSMF) 7,53, igual com qualidade 25, 50 e 75; VP8 5,01
(~8 s de gravação por s de vídeo); VP9 4,55 (~26 s por s); AV1 não concluiu.
**Confirmado.** A estimativa de ~22 GB por set de 50 min é **informado/não
verificado**. Compressão com controle de taxa na #24.

## Memória ao exibir o resultado — 26/12/2026 (#14)
| Item | Valor | Status |
|---|---|---|
| Pico de RAM do Streamlit, saída de 710 MB, interface real | 90 MB (antes, 1.492 MB na #15) | **confirmado** |

Medição única, no Chrome headless. A saída veio de um vídeo sintético curto,
completado até 710 MB com dados de preenchimento.

## Linha de base a medir
Versões de Python/PyTorch/OpenCV/YOLO; resolução, FPS e duração do vídeo; tamanho de entrada/saída; tempo de carregamento do modelo; tempo total; quadros processados por segundo; uso máximo de RAM, CPU e disco. Registrar máquina, modelo e configurações para comparação.

## Estratégia incremental
1. Executar vídeo curto e medir baseline no hardware real.
2. Garantir leitura em streaming por frame e uma execução por vez.
3. Inspecionar gargalos de inferência, gravação e codec.
4. Avaliar resolução, frequência de inferência e modelo menor **somente** comparando qualidade de detecção e custo.
5. Repetir medições com o mesmo vídeo e configuração; registrar trade-offs.

Não prometer tempo real ou velocidade sem evidência. Não sacrificar precisão sem avaliação, especialmente da bola pequena.
