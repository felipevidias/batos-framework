# Protocolo de reprodutibilidade

## Ambiente

1. Criar ambiente virtual.
2. Instalar o projeto com dependências de desenvolvimento.
3. Executar lint, testes e compilação.
4. Gerar o lock do sistema operacional.
5. Registrar versão do Python, sistema e commit Git.

## Validação local

```bash
ruff check .
pytest -q
python -m compileall -q src
```

## Congelamento de dependências

macOS:

```bash
python scripts/freeze_dependencies.py \
  --output requirements-lock-macos.txt
```

Windows:

```powershell
python scripts/freeze_dependencies.py `
  --output requirements-lock-windows.txt
```

Os locks por sistema operacional devem ser preservados separadamente porque algumas dependências possuem distribuições específicas de plataforma.

## Execução científica

Cada execução deve preservar:

- configuração YAML completa;
- commit Git;
- versão do pacote;
- informações do ambiente;
- caminhos de entrada;
- hashes das entradas;
- parâmetros estimados;
- tempo;
- pico de RAM;
- predição final;
- métricas;
- relatório de erros estruturais.

## Conjunto de teste

O conjunto de teste deve permanecer congelado. Nenhum parâmetro pode ser escolhido observando seus resultados.

## Nomenclatura

```text
<scan>_<crop>_<method>_<preset>_<version>
```

Exemplo:

```text
EFRGP01_00_crop04_batos_ls_auto_paper_v1
```

## Resultados mínimos

- métricas em IoU 0.25, 0.50 e 0.75;
- TP, FP e FN;
- precisão, recall e F1;
- split, merge, missed e spurious;
- tempo e memória;
- parâmetros;
- figuras qualitativas;
- logs completos.
