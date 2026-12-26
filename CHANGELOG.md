# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.
O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o
versionamento segue [SemVer](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Alterado
- A saída do `run.py` passa a ser H.264 (`avc1`), reproduzível no Chrome, com
  fallback para mp4v se o encoder não estiver disponível. Argumentos e extensão
  `.mp4` não mudam. Num vídeo real de 94 s, o tempo foi de 181,31 s (antes,
  197,48 s), mas a saída ficou com cerca do dobro do tamanho (#15, #24).
- Ao iniciar, uma execução apaga os restos de execuções interrompidas:
  `.partial.mp4` em `data/outputs` e uploads abandonados em `data/work`.
  Resultados concluídos não são apagados (#20).
- O botão "Baixar vídeo anotado" passa a ser um link para o arquivo local, que o
  Streamlit abre em nova aba (#14).

### Corrigido
- O resultado é enviado ao navegador direto do disco, sem ocupar a memória do
  Streamlit. Com uma saída de 710 MB, o pico foi de 90 MB; antes, 1.492 MB (#14).
- No Windows, se o Streamlit cair durante uma execução, o `run.py` é encerrado
  junto, em vez de continuar como processo órfão com a trava livre (#20).

## [0.1.0] - 2026-12-18

Primeira versão do MVP local (Fase 1 do `docs/roadmap.md`): interface Streamlit
em `127.0.0.1` para processar vídeos gravados de vôlei de praia em CPU.

### Adicionado
- Interface Streamlit local com tema escuro, fluxo Configuração → Processamento →
  Resultado, upload controlado de vídeo e modelo, CPU por padrão e CUDA opcional.
- Adaptador `app/runner.py`, que valida a requisição, executa a CLI por
  subprocesso sem shell e impede execuções simultâneas com trava de arquivo.
- CLI baseline `run.py` (`VIDEO --out SAIDA --model MODELO --device cpu|cuda`),
  com detecção YOLOv8n das classes `person` e `sports ball` e MP4 anotado.
- Homologação com vídeo real em CPU: 94 s em 1080p processados em 197,48 s num
  Intel Core i5-8400, com medições de RAM, CPU e disco (#2).
- Aviso na interface quando o codec da saída pode não ser reproduzido pelo
  navegador, indicando o download (#3).
- Teste automatizado da integridade dos bytes entregues pelo botão de download (#4).
- Testes da trava com processos reais: bloqueio e liberação após encerramento
  inesperado (#5).
- CI no Windows (Python 3.13, Ruff e pytest) e fluxo com GitHub Issues + Projects.

### Corrigido
- No Windows, uma segunda execução simultânea era rejeitada com a mensagem
  "Não foi possível iniciar o pipeline." em vez de "Já existe um processamento
  em andamento." (#5).
- README: os comandos de instalação deixam de depender de `Activate.ps1`, que a
  política de execução padrão do Windows bloqueia (#9).

### Limitações conhecidas
- A saída mp4v não é reproduzida no Chrome; o download funciona (#15).
- Se o Streamlit cair durante uma execução, o `run.py` fica órfão e a trava é
  liberada (#20).
- O Streamlit carrega a saída inteira na memória ao exibir o resultado (#14).
- Não há progresso durante o processamento (#17) nem timeout (#16).
- O baseline genérico não detecta bem a bola parada e não faz tracking.
- O pipeline original não foi recuperado (#8).
- O repositório ainda não tem licença (#7).

Detalhes na seção "Limitações conhecidas da v0.1.0" do
[README da tag](https://github.com/VitorBRLK/beach-volleyball-vision/blob/v0.1.0/README.md).

[Unreleased]: https://github.com/VitorBRLK/beach-volleyball-vision/compare/v0.1.0...HEAD

[0.1.0]: https://github.com/VitorBRLK/beach-volleyball-vision/releases/tag/v0.1.0
