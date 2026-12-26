# Beach Volleyball Vision

Interface Streamlit local para acionar, por subprocesso, um pipeline existente de
análise de partidas gravadas de vôlei de praia. A interface usa CPU por padrão,
valida arquivos, impede duas execuções simultâneas e disponibiliza o vídeo gerado.

## Estado

Versão **v0.1.0** (MVP local). Mudanças em [CHANGELOG.md](CHANGELOG.md).

**Confirmado:** a camada web, o adaptador, a CLI baseline e os testes estão presentes.

**Confirmado (18/12/2026, clone limpo no Windows 10):** com Python 3.13.17, a
instalação abaixo resolveu Streamlit 1.67.0, OpenCV 5.0.0, Ultralytics 8.4.211,
PyTorch 2.16.0+cpu, pytest 9.2.0 e Ruff 0.17.4. O PyTorch não está fixado em
`requirements.txt`, então outra instalação pode resolver outra versão. Os testes
e o lint passaram e a interface respondeu HTTP 200 em `127.0.0.1`. Um vídeo real
de 94 s em 1080p foi processado em CPU (Intel Core i5-8400) em 197,48 s; ver
`docs/performance.md`.

**Confirmado:** o pipeline original não foi recuperado. Com autorização explícita,
foi criado `run.py` como baseline mínimo para detectar as classes genéricas
`person` e `sports ball` e gerar um MP4 anotado.

## Estrutura

- `streamlit_app.py`: entrada da interface e rota dos resultados.
- `streamlit_page.py`: página executada pela entrada.
- `run.py`: CLI baseline de inferência YOLO quadro a quadro.
- `app/web.py`: formulário, estados e apresentação do resultado.
- `app/media.py`: envia os resultados ao navegador direto do disco.
- `app/server.py`: abre o navegador e limita a espera ao encerrar.
- `app/runner.py`: validação do contrato, trava e subprocesso da CLI.
- `app/process_guard.py`: encerra o `run.py` se o Streamlit cair (Windows).
- `app/validation.py`: validação OpenCV e de modelo.
- `app/storage.py`: arquivos temporários controlados.
- `tests/`: testes unitários sem inferência pesada.
- `docs/workflow.md`: fluxo de trabalho e acompanhamento por GitHub Issues + Projects.

## Contrato da CLI

O contrato abaixo está **confirmado** por testes e smoke sintético:

```powershell
.\.venv\Scripts\python.exe run.py VIDEO --out SAIDA --model MODELO --device cpu
```

O arquivo `run.py` permanece na raiz. O baseline não implementa tracking,
identificação de atletas, ações, rallies, placar ou estatísticas.

## Preparação e execução

Os comandos abaixo foram **confirmados** em 18/12/2026, no Windows 10 PowerShell,
num clone limpo. Se o Python 3.13 não estiver instalado, a instalação usada na
verificação foi:

```powershell
winget install --id Python.Python.3.13 --exact --version 3.13.17 --scope user
```

Depois, na pasta do repositório:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Os comandos chamam o Python do `.venv` diretamente. **Não é preciso** rodar
`.\.venv\Scripts\Activate.ps1`. Com a política de execução padrão do Windows
(`Restricted`), esse script é bloqueado, e um `py -m pip` depois de uma ativação
que falhou instalaria as dependências no Python global.

A configuração versionada restringe o servidor a `127.0.0.1`. Não altere o bind
para uma interface de rede sem avaliar os riscos. O peso local não é versionado.
Para preparar explicitamente o modelo padrão em uma nova instalação:

```powershell
New-Item -ItemType Directory -Force models
.\.venv\Scripts\python.exe -c "from ultralytics import YOLO; YOLO('models/yolov8n.pt')"
```

Esse comando baixa o peso; execute-o somente com autorização e acesso à rede. Se
`models/yolov8n.pt` existir, a interface o usa por padrão. Um upload `.pt` ou
`.onnx` personalizado substitui o modelo padrão na execução atual.

## Testes e lint

Com as dependências de desenvolvimento instaladas:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
```

Status atual: **confirmado**, com 32 testes aprovados e Ruff sem ocorrências,
também na CI do Windows. Consulte `docs/current-state.md` e `docs/test-plan.md`
para evidências e pendências.

## Limites do MVP

Sem placar, estatísticas, identificação nominal, classificação de ações,
rallies automáticos, 3D, API, banco, autenticação ou processamento em nuvem.

## Limitações conhecidas

Lista atualizada depois da v0.1.0. A lista publicada com a versão está no
[README da tag v0.1.0](https://github.com/VitorBRLK/beach-volleyball-vision/blob/v0.1.0/README.md).

- **Reprodução no navegador (resolvida após a v0.1.0, #15):** a saída passou a
  ser H.264 e toca no Chrome. Se o encoder H.264 do Windows (Media Foundation)
  não estiver disponível, o `run.py` volta para mp4v, e a interface mostra um
  aviso e oferece o download.
- **Queda do Streamlit durante uma execução (resolvida após a v0.1.0, #20):** no
  Windows, o `run.py` é encerrado junto. O processamento é perdido, e os arquivos
  temporários ficam em disco até a execução seguinte. Fora do Windows, o
  `run.py` ainda pode ficar órfão. Ver [#20](https://github.com/VitorBRLK/beach-volleyball-vision/issues/20).
- **Memória ao exibir o resultado (resolvida após a v0.1.0, #14):** o vídeo é
  lido do disco em blocos. Com uma saída de 710 MB, o pico do Streamlit foi de
  90 MB (antes, 1.492 MB). Ver
  [#14](https://github.com/VitorBRLK/beach-volleyball-vision/issues/14).
- **Tamanho da saída:** com H.264, cerca de 7,5 MB por segundo de vídeo em 1080p30,
  ou cerca de 12,8 vezes a entrada no caso medido. O encoder do Windows não
  permite ajustar a qualidade. Um set de 50 min geraria cerca de 22 GB
  (estimativa). Ver [#24](https://github.com/VitorBRLK/beach-volleyball-vision/issues/24).
  Os resultados em `data/outputs/` não são apagados automaticamente.
- **Upload limitado a 200 MB** (padrão do Streamlit): vídeos de um set inteiro
  (1–2 GB) são recusados. Ver [#23](https://github.com/VitorBRLK/beach-volleyball-vision/issues/23).
- **Sem progresso nem timeout:** a interface mostra só "Processando vídeo" até
  o fim. Ver [#17](https://github.com/VitorBRLK/beach-volleyball-vision/issues/17)
  e [#16](https://github.com/VitorBRLK/beach-volleyball-vision/issues/16).
- **Qualidade da detecção (baseline YOLOv8n genérico):** nos quadros inspecionados,
  as atletas foram detectadas, o público também recebe caixas e bolas paradas na
  areia não foram detectadas. Não há tracking nem métricas de precisão.
- **Pipeline original:** não foi recuperado; o `run.py` é um baseline. Ver
  [#8](https://github.com/VitorBRLK/beach-volleyball-vision/issues/8).
- **Licença:** o repositório ainda não tem licença, então todos os direitos ficam
  reservados. **Informado/não verificado:** o Ultralytics e o peso `yolov8n.pt`
  são distribuídos sob AGPL-3.0. Ver [#7](https://github.com/VitorBRLK/beach-volleyball-vision/issues/7).
- **Desempenho:** medido em uma máquina e com um vídeo; não generalizar.

