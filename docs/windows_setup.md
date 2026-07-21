# Preparação da estação Windows

## Hardware previsto

- GPU NVIDIA RTX 5070;
- 32 GB de RAM;
- SSD de 1 TB;
- dados externos com aproximadamente 80 GB.

## Pré-requisitos

- Git;
- Python 3.12;
- drivers NVIDIA atualizados;
- PowerShell;
- espaço livre para dados, resultados e cache.

## Instalação

Abra o PowerShell:

```powershell
git clone git@github.com:felipevidias/batos-framework.git
cd batos-framework

powershell -ExecutionPolicy Bypass `
  -File scripts/windows/setup_windows.ps1
```

Ative o ambiente em sessões futuras:

```powershell
.\.venv\Scripts\Activate.ps1
```

Valide:

```powershell
powershell -ExecutionPolicy Bypass `
  -File scripts/windows/validate_windows.ps1
```

## Criar a árvore externa

```powershell
python scripts/create_external_data_tree.py `
  --data-root "D:/BA-TOS-DATA" `
  --runs-root "D:/BA-TOS-RUNS" `
  --cache-root "D:/BA-TOS-CACHE"
```

## Configurar caminhos

Copie:

```powershell
Copy-Item `
  configs/paths/windows.example.yaml `
  configs/paths/windows.local.yaml
```

Edite apenas `windows.local.yaml`. Arquivos `*.local.yaml` não devem ser enviados ao Git.

## Executar os crops

Preencha `manifests/crops_12.local.csv` a partir do template e execute:

```powershell
powershell -ExecutionPolicy Bypass `
  -File scripts/windows/run_real_crops.ps1 `
  -Manifest manifests/crops_12.local.csv
```

## Experimentos pesados

- 12 crops;
- baselines;
- ablações completas;
- análise de sensibilidade;
- tiles e slabs;
- volume inteiro;
- ParticleSeg3D;
- BA-TOS++.
