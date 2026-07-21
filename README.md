# BA-TOS Framework

<!-- BATOS-MAC-FINALIZATION-START -->

## BA-TOS Framework

Framework reprodutível para segmentação de instâncias 3D de grãos em volumes de micro-CT usando Tree of Shapes, rejeição de fundo boundary-aware, watershed controlado por marcadores, BA-TOS-LS e BA-TOS-LS-AUTO.

### Estado do projeto

- versão estável de engenharia: `v0.1.0`;
- pipeline histórico reproduzido por testes de regressão;
- execução sintética ponta a ponta;
- CLIs para segmentação, avaliação, ablação, sensibilidade e benchmark;
- dados reais mantidos fora do Git;
- testes pesados planejados para estação Windows.

### Instalação rápida no macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

### Pipeline completo

```bash
batos-segment --config configs/synthetic_ls_auto.yaml
```

### Comandos principais

```bash
batos-preprocess --help
batos-tos-seed --help
batos-background --help
batos-markers --help
batos-local-split --help
batos-local-split-auto --help
batos-evaluate --help
batos-ablation --help
batos-sensitivity --help
batos-compare-methods --help
```

### Estrutura documental

- [Arquitetura](docs/architecture.md)
- [Organização dos dados](docs/data_layout.md)
- [Reprodutibilidade](docs/reproducibility.md)
- [Preparação do Windows](docs/windows_setup.md)
- [Checklist dos experimentos](docs/experiment_checklist.md)
- [Comandos e fluxos](docs/commands.md)

### Política de dados

Os volumes reais, ground truths, predições volumosas e caches não devem ser versionados. Use uma raiz externa, por exemplo:

```text
D:\BA-TOS-DATA
D:\BA-TOS-RUNS
D:\BA-TOS-CACHE
```

Os manifests versionados registram apenas identificadores, caminhos e metadados necessários à reprodução.

### Desenvolvimento

```bash
make test
make lint
make ci
make freeze
```

### Referência de versão

A versão `v0.1.0` representa:

- migração do BA-TOS histórico;
- BA-TOS-LS e BA-TOS-LS-AUTO;
- pipeline configurável;
- avaliação de instâncias;
- infraestrutura de benchmark e análise experimental.

<!-- BATOS-MAC-FINALIZATION-END -->
Scientific framework for 3D grain instance segmentation using Tree of Shapes.

Work in progress.
