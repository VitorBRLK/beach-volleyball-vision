# Estado atual — auditoria atualizada em 11/11/2026

## Escopo auditado

**Confirmado:** antes desta implementação, a raiz continha apenas `AGENTS.md`,
`README.md` e arquivos em `docs/`. Não havia `run.py`, manifesto de dependências,
testes, modelos, vídeos, módulos Python ou repositório Git inicializado. A listagem
foi feita com `Get-ChildItem -Force` e `rg --files`.

Na auditoria inicial, o launcher `py` respondeu `No installed Python found!`.
**Confirmado após configuração:** Python 3.13.17 foi instalado para o usuário e o
ambiente virtual `.venv` foi criado. Streamlit 1.67.0, OpenCV 5.0.0, pytest 9.2.0
e Ruff 0.17.4 foram importados/executados. O launcher também identificou um Python
3.14.3 preexistente, que não foi alterado.

## Implementação presente

| Item | Evidência | Estado |
|---|---|---|
| Entrada Streamlit | `streamlit_app.py`; `app/web.py` | **confirmado** por inspeção e smoke HTTP |
| Dashboard e tema escuro | `app/web.py`; `.streamlit/config.toml` | **confirmado** por inspeção e teste de UI |
| Bind local | `.streamlit/config.toml:2` (`127.0.0.1`) | **confirmado** por inspeção e HTTP 200 em `127.0.0.1:8501` |
| Upload controlado | `app/storage.py:15` | **confirmado** por inspeção |
| Validação de vídeo/modelo | `app/validation.py` | **confirmado** por inspeção |
| Adaptador da CLI | `app/runner.py:101` | **confirmado** por inspeção |
| Subprocesso sem shell | `app/runner.py:137` | **confirmado** por inspeção |
| Exclusão mútua | `app/runner.py:51` | **confirmado** por inspeção |
| CPU padrão e CUDA opcional | `app/runner.py`; `app/web.py` | **confirmado** por inspeção |
| Reprodução e download | `app/web.py` | **confirmado** por inspeção |
| Testes com mocks | `tests/test_runner.py`; `tests/test_validation.py`; `tests/test_web.py` | **confirmado**: 15 aprovados |

Os uploads são copiados em blocos para `data/work/<sessão>` com nomes UUID,
e os resultados usam nomes únicos em `data/outputs`. Entradas temporárias são
removidas após a tentativa; resultados não são apagados automaticamente.

## Pipeline de visão

**Informado/não verificado:** o contrato do briefing indica:

```text
run.py VIDEO --out SAIDA --model MODELO --device cpu|cuda
```

**Confirmado:** o pipeline original continua ausente. Em 11/11/2026, após
autorização explícita, foi criado um baseline em `run.py` que respeita esse
contrato, executa detecção YOLO de pessoa/bola e gera vídeo anotado. A
compatibilidade com o pipeline original continua **informado/não verificado**.

## Requisitos e aceite relacionados

- RF-001–010, RNF-001–008 e CA-001–006: camada de integração **confirmado** por
  inspeção e testes unitários/de UI; inferência baseline em vídeo sintético
  **confirmado**; vídeo real do usuário **planejado**.
- RF-011 e CA-007: contrato da nova CLI baseline **confirmado**; preservação do
  pipeline original **informado/não verificado**, pois ele não foi fornecido.
- CA-008: **confirmado**; 21 testes passaram e Ruff não encontrou ocorrências.
- RF-012: **fora de escopo**.

## Lacunas e riscos restantes

- Obter o pipeline original, se ele existir, e comparar seu comportamento com o
  baseline antes de substituir ou ampliar algoritmos.
- Executar com o vídeo real autorizado; validar precisão, tempo em CPU, reprodução,
  consumo de disco e concorrência no Windows.
- Definir licença e política de retenção dos resultados.
- Inspeção visual em navegador real e viewport estreita: **informado/não
  verificado** em 10/11/2026 porque não havia navegador conectado à sessão. O
  smoke automatizado do Streamlit e a resposta HTTP 200 foram confirmados.

## Modernização da interface — 10/11/2026

**Confirmado:** `app/web.py` organiza a experiência em Configuração →
Processamento → Resultado, apresenta somente estados verificáveis do pipeline,
da sessão e do bind local, mantém CPU como padrão e desabilita o CTA quando
faltam uploads, há execução ativa ou `run.py` está ausente. O resultado e o
download continuam condicionados à saída real verificada pelo adaptador.

**Confirmado:** `.streamlit/config.toml` aplica tema escuro e `app/web.py` usa
CSS complementar responsivo com foco visível. Nenhuma dependência foi adicionada
e os contratos de `app/runner.py`, `app/validation.py` e `app/storage.py` não
foram alterados.

**Fora de escopo:** estatísticas esportivas, histórico fictício, progresso
percentual sem fonte, mudanças em YOLO/tracking e reconstrução do pipeline.

## Baseline YOLO autorizado — 11/11/2026

**Confirmado:** o usuário autorizou a criação de um baseline para substituir a
lacuna do pipeline original e autorizou o download das dependências e do peso.
Foi criado `run.py` com o contrato `VIDEO --out SAIDA --model MODELO --device`,
mantendo CPU como padrão e o subprocesso isolado da interface.

**Confirmado:** `requirements.txt` inclui `ultralytics==8.4.211`. O ambiente
resolveu Ultralytics 8.4.211 e PyTorch 2.15.0+cpu; `torch.cuda.is_available()`
retornou `False`. O peso `models/yolov8n.pt` foi baixado localmente, possui
6.549.796 bytes e SHA-256
`F59B3D833E2FF32E194B5BB8E08D211DC7C5BDF144B90D2C8412C47CCFC83B36`.
O arquivo é ignorado pelo Git e não faz parte do código versionado.

**Confirmado:** a CLI filtra as classes `person` e `sports ball`, processa quadro
a quadro, recusa sobrescrita e remove saída parcial após falha. O upload manual de
modelo continua disponível; quando nenhum modelo personalizado é enviado, a UI
usa o peso padrão local e o copia para a área controlada da sessão.

**Confirmado:** RF-003–005, RNF-002/003/005/006/008, CA-003/007/008 e BL-017
foram cobertos por inspeção, testes com mocks e smoke sintético. A suíte concluiu
com `21 passed in 6.55s`; Ruff retornou `All checks passed!`. Um smoke real em CPU
processou dois quadros, retornou código 0 e gerou MP4 de 2.540 bytes legível pelo
OpenCV.

**Informado/não verificado:** a precisão do YOLOv8n no vídeo real, a detecção da
bola pequena, o tempo total no hardware-alvo e a reprodução do resultado real no
navegador. O vídeo do usuário não foi processado automaticamente.

**Fora de escopo:** o baseline não implementa tracking, identidade persistente,
ações esportivas, rallies, placar, estatísticas ou reconstrução 3D.


## Fluxo de trabalho e acompanhamento — 05/12/2026

**Confirmado:** o acompanhamento de tarefas passou para GitHub Issues + Projects,
descrito em `docs/workflow.md`. Foram adicionados templates de issue
(`.github/ISSUE_TEMPLATE/`), template de PR (`.github/pull_request_template.md`)
e CI (`.github/workflows/ci.yml`, Windows, Python 3.13, Ruff + pytest). A skill
de frontend foi movida de `.agents/skills/` para `.claude/skills/`, caminho lido
pelo Claude Code.

**Confirmado:** em ambiente Linux com Python 3.13.18, sem Ultralytics/PyTorch
instalados, `pytest -q` resultou em `21 passed` e `ruff check .` em
`All checks passed!`; o import de Ultralytics/PyTorch em `run.py` é tardio.

**Informado/não verificado:** a primeira execução da CI no GitHub Actions.
**Planejado:** criação do quadro no GitHub Projects (feita pela interface web)
e migração dos itens BL pendentes para issues.

**Confirmado:** `.claude/settings.json` declara o marketplace
`obra/superpowers-marketplace` e habilita `superpowers@superpowers-marketplace`
para quem abrir o projeto no Claude Code (efetivo apenas em pasta confiável). O
código do plugin não é versionado. A precedência das regras do repositório sobre
as do plugin está registrada em `CLAUDE.md` e `docs/workflow.md`.

**Confirmado (05/12/2026):** `docs/workflow.md` define os pontos de decisão da IA
(aprovação do plano antes de implementar, decisões que exigem pergunta e PR sem
merge pela IA), referenciados em `CLAUDE.md` (issue #11).

## Homologação com vídeo real — 17/12/2026 (issue #2)

**Confirmado:** este checkout não tinha `.venv`, `models/`, `data/` nem Python
instalado. Com autorização, foram instalados Python 3.13.17 (winget, escopo do
usuário) e as dependências de `requirements-dev.txt`; o peso `models/yolov8n.pt`
foi obtido e conferido (6.549.796 bytes, mesmo SHA-256). PyTorch resolveu
**2.16.0+cpu**, diferente do 2.15.0+cpu registrado antes, porque não está fixado
em `requirements.txt`. `pytest -q`: `21 passed`; Ruff: `All checks passed!`.

**Confirmado:** hardware-alvo definido pelo responsável: Intel Core i5-8400,
16 GB RAM, Windows 10 Pro 19045, sem CUDA (ver `docs/performance.md`).

**Confirmado:** fluxo Streamlit completo em `127.0.0.1:8501` com vídeo real
autorizado (1920x1080, 30 fps, 94,4 s, 2.831 quadros legíveis; o último quadro
declarado está corrompido na própria entrada), CPU e modelo padrão. Estado
concluído; "Tempo medido: 197.48 s"; saída MP4 de 363.941.474 bytes com os mesmos
2.831 quadros, resolução e FPS. Entrada temporária removida, nenhum `.partial.mp4`
restante e trava liberada. RAM: pico 690,5 MB durante a execução e 842,8 MB após
exibir o resultado; CPU média 90,3%. Cobre CA-001, CA-003 e CA-004; CA-005 na
parte de geração do arquivo.

**Confirmado (qualitativo, 6 quadros):** atletas em primeiro plano detectadas;
público ao fundo também recebe caixas (o baseline não distingue atletas); bolas
paradas na areia não detectadas; uma bola no ar detectada com confiança 0,27.
Nenhuma métrica numérica de precisão foi calculada.

**Informado/não verificado:** relato do usuário de que o player não exibiu o
vídeo (saída mp4v/FMP4) e de que o download funcionou. Verificação formal: #3
(reprodução) e #4 (integridade do download).

**Lacunas novas:**
- Após concluir, o processo Streamlit passou de cerca de 193 MB para 835 MB.
  Causa provável, **informado/não verificado**: `st.video` e `st.download_button`
  em `app/web.py:503-505` carregam a saída inteira na memória; possível conflito
  com RNF-003.
- A saída mp4v ficou 6,6× maior que a entrada H.264; risco de disco em vídeos longos.
- O subprocesso não tem timeout em `app/runner.py`; não causou problema nesta execução.

## Aviso de reprodução e inspeção no navegador — 17/12/2026 (issue #3)

**Confirmado:** `app/validation.py` passou a expor `read_video_codec(path)`, que
lê o FourCC com OpenCV, e `BROWSER_PLAYABLE_CODECS` (`avc1`, `h264`, `vp80`,
`vp90`, `av01`). Em `app/web.py`, `_render_result` mostra `st.warning` antes do
player quando o codec não está nesse conjunto ou não pode ser identificado. O
aviso indica o botão "Baixar vídeo anotado". O player e o download não mudaram.
`run.py`, o runner e as dependências também não mudaram. `pytest -q`:
`27 passed`; Ruff: `All checks passed!`.

**Confirmado (relato do responsável, Chrome, versão não informada):** o desktop
ficou legível, o CTA fica desabilitado sem upload, o foco é visível com Tab, o
aviso FMP4 aparece antes do player, o player não reproduz a saída e o download
funciona. A 375 px não houve rolagem horizontal nem elementos cortados.

**Limitação:** o servidor não sabe se o navegador realmente reproduziu o vídeo;
o aviso se baseia só no codec. Um H.264 com perfil sem suporte não geraria
aviso. O RF-007 (vídeo compatível com navegador) continua **parcial** até a #15.

**Planejado:** acompanhamento de progresso do processamento, pedido pelo
responsável durante a inspeção. Exige que `run.py` informe o andamento, o que
muda a saída da CLI; tratado na #17.

## Integridade do download — 17/12/2026 (issue #4)

**Confirmado:** `tests/test_web.py::test_download_button_serves_exact_output_bytes`
renderiza `_render_result` via `AppTest` com um vídeo mp4v real e captura o que
`app/web.py` entrega ao `st.download_button`. Ele confere SHA-256, tamanho,
`file_name` e `mime="video/mp4"`. Uma alteração temporária que entregava 1 byte
a menos fez o teste falhar; ela foi desfeita. `app/`, `run.py` e as dependências
não mudaram. `pytest -q`: `28 passed`; Ruff: `All checks passed!`.

**Confirmado (evidência indireta):** o arquivo baixado pelo responsável na #2 e
a saída gerada na #3, com o mesmo vídeo e a mesma configuração, têm 363.941.474
bytes e o mesmo SHA-256. A saída original da #2 foi apagada antes da
comparação, então o download não foi comparado com o arquivo exato que lhe deu
origem. Por decisão do responsável, não houve nova verificação manual direta.
O determinismo observado vale apenas para este vídeo, este modelo e CPU.

**Limitação:** o `AppTest` não expõe os bytes do botão (só uma URL simulada); o
teste lê o conteúdo no ponto em que a interface o entrega ao Streamlit. O
consumo de memória do download continua na #14.

## Trava com processos reais — 18/12/2026 (issue #5)

**Confirmado (bug corrigido):** no Windows, `msvcrt.locking` aplica bloqueio
obrigatório ao byte 0 de `data/.processing.lock`. Uma segunda tentativa lia esse
byte antes de travar (`handle.read(1)`) e recebia `PermissionError`, fora do
`try`. O runner tratava como `OSError` genérico e mostrava "Não foi possível
iniciar o pipeline." em vez de "Já existe um processamento em andamento." O
subprocesso já não iniciava, então o CA-006 valia, mas a mensagem feria o CA-004.
Com aprovação do responsável, a leitura e a escrita do byte passaram para dentro
do mesmo `try` em `ExecutionLock.__enter__` (`app/runner.py`); nenhuma outra
mudança em `app/`.

**Confirmado:** `tests/test_execution_lock.py` usa processos reais, sem
inferência: bloqueio entre processos, bloqueio no próprio processo (só no
Windows), liberação em até 5 s após `kill` do detentor (sem trava órfã; o
arquivo `.processing.lock` continua no disco por design) e rejeição pelo
`PipelineRunner` sem chamar `subprocess.run`. Uma mutação que remove o
`msvcrt.locking` faz os 4 falharem. `pytest -q`: `32 passed`; Ruff:
`All checks passed!`.

**Confirmado (lacuna nova, #20):** a trava pertence ao processo do Streamlit,
não ao `run.py` filho. Num diagnóstico com `run.py` falso, ao matar o pai o filho
continuou vivo e a trava ficou livre, então uma nova execução poderia começar em
paralelo com o órfão.

## Versão v0.1.0 — 18/12/2026 (issue #9)

**Confirmado:** as issues P0 da Fase 1 (#2, #3, #4 e #5) estão fechadas, e a
`main` em `6611a09` foi verificada num clone limpo seguindo o README:
- venv e `pip install` com retorno 0;
- `32 passed` e Ruff limpo;
- smoke do Streamlit com HTTP 200 em `127.0.0.1`.

O passo `Activate.ps1` do README antigo é bloqueado pela política padrão
`Restricted`. O README passou a chamar `.\.venv\Scripts\python.exe` diretamente.
Também foram criados `CHANGELOG.md` e a seção "Limitações conhecidas da v0.1.0"
no README.

| CA | Status na v0.1.0 |
|---|---|
| CA-001, CA-002, CA-003, CA-004, CA-008 | **confirmado** |
| CA-005 | **parcial**: download íntegro (#4); reprodução no navegador falha (#15) |
| CA-006 | **confirmado, com exceção**: queda do Streamlit deixa órfão (#20) |
| CA-007 | **confirmado no baseline**; pipeline original ausente (#8) |

**Decisão do responsável:** publicar com essas limitações e **sem `LICENSE`**
(definição na #7). **Informado/não verificado:** o Ultralytics e o peso
`yolov8n.pt` usam AGPL-3.0.

**Confirmado (18/12/2026):** tag `v0.1.0` e release publicadas com autorização
do responsável; a #9 foi fechada.

## Saída em H.264 — 18/12/2026 (issue #15)

**Confirmado:** `run.py` ganhou `OUTPUT_CODECS = ("avc1", "mp4v")` e
`_open_writer`. A gravação tenta H.264 primeiro e, se o gravador não abrir, usa
mp4v e registra um WARNING. Argumentos, extensão e mensagens da CLI não
mudaram, e `app/` também não. `pytest -q`: `36 passed`; Ruff limpo.

**Confirmado:** com o vídeo real, pela UI, o tempo foi de 181,31 s. A saída
`h264` tem 2.831 quadros. O responsável relatou que o vídeo toca no Chrome, que
o aviso de codec não aparece e que o download funciona. O RF-007 e o CA-005
ficam **confirmados**.

**Confirmado (piora):** a saída ficou com 709.819.943 bytes, cerca do dobro do
mp4v. O H.264 é gravado pelo Media Foundation, que ignora
`VIDEOWRITER_PROP_QUALITY`. O FFmpeg do OpenCV não grava H.264, e VP8, VP9 e
AV1 são lentos demais. Após exibir o resultado, o Streamlit chegou a 1.492 MB
(#14). Por decisão do responsável, a #15 é entregue assim. A compressão com
encoder de taxa controlada, que é dependência nova, vai para a #24.

**Planejado:** o responsável informou sets de 30–50 min. O limite de upload
padrão (200 MB) foi registrado na #23.

## Encerramento do run.py com o Streamlit — 24/12/2026 (issue #20)

**Confirmado:** `app/process_guard.py` associa o `run.py` a um Job Object do
Windows (`ctypes`, sem nova dependência). Em `tests/test_process_guard.py`, com
processos reais e um `run.py` falso, o pai é morto durante a execução, o filho
para e a trava é readquirida. O mesmo teste falhava antes da correção. Se o
vínculo não puder ser criado, o filho é encerrado e a execução falha.

**Confirmado:** com a trava adquirida, `remove_interrupted_leftovers`
(`app/storage.py`) apaga `.*.partial.mp4` em `data/outputs` e, em `data/work`,
somente arquivos com nome gerado pelo sistema. Os arquivos da execução atual e os
resultados concluídos são mantidos. `run.py` não mudou.

**Limitações:** fora do Windows não há vínculo; uma queda entre iniciar o filho e
associá-lo ainda deixaria um órfão; os restos ficam em disco até a execução
seguinte; um upload feito em outra aba no momento da limpeza pode ser perdido.

**Planejado:** homologação com a interface e vídeo real (não executada).

## Resultado sem carregar o vídeo na memória — 26/12/2026 (issue #14)

**Confirmado:** a causa era o armazenamento em memória do Streamlit. `st.video` e
`st.download_button` guardavam, cada um, uma cópia do arquivo. Agora
`app/media.py` serve `data/outputs` por uma rota própria, `streamlit_app.py`
declara essa rota e a página fica em `streamlit_page.py`. O comando de execução,
`run.py` e `requirements.txt` não mudaram.

**Confirmado:** na interface real, com Chrome headless, um vídeo sintético curto foi
enviado, processado em CPU e reproduzido. Com a saída completada até 710 MB, o
pico de RAM do Streamlit foi de 90 MB, o vídeo tocou e o download veio inteiro.
O servidor continua escutando somente em `127.0.0.1`.

**Confirmado:** a revisão do PR #27 encontrou duas regressões do `st.App`: o navegador
não abria sozinho e o servidor não encerrava com um envio parado. `app/server.py`
corrige ambas, com testes em `tests/test_server.py` que falhavam antes.

**Limitações:** o upload ainda usa memória (#23); não há autenticação na rota. Ao
encerrar o servidor, um download em andamento é interrompido após 3 s.

**Planejado:** homologação com vídeo real e clique no download pelo responsável.
