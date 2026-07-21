# Organização externa dos dados

## Regra central

Os aproximadamente 80 GB de dados não devem ser copiados para o Git nem armazenados dentro do diretório de trabalho do repositório.

## Estrutura recomendada no Windows

```text
D:\BA-TOS-DATA\
├── raw\
│   ├── EFRGP01_00\
│   └── EFRGP01_01\
├── ground_truth\
│   ├── crops\
│   └── full_volumes\
├── baselines\
│   ├── macke\
│   ├── otsu_watershed\
│   ├── h_extrema\
│   └── particleseg3d\
├── derived\
│   ├── normalized\
│   ├── tiles\
│   └── pseudo_labels\
└── manifests\
```

```text
D:\BA-TOS-RUNS\
├── crops\
├── ablations\
├── sensitivity\
├── benchmarks\
├── tiles\
└── full_volume\
```

```text
D:\BA-TOS-CACHE\
├── trees\
├── distance_transforms\
└── temporary_tiles\
```

## Estrutura opcional no macOS

```text
/Volumes/BA-TOS-DATA/
/Volumes/BA-TOS-RUNS/
/Volumes/BA-TOS-CACHE/
```

No Mac, use apenas fixtures sintéticas e amostras pequenas. O objetivo é desenvolvimento, documentação e testes de regressão.

## Integridade

Para cada volume real, registre:

- caminho relativo;
- tamanho em bytes;
- `SHA-256`;
- shape;
- dtype;
- voxel spacing;
- scan;
- crop;
- versão da anotação.

## Criação automática

```bash
python scripts/create_external_data_tree.py \
  --data-root "D:/BA-TOS-DATA" \
  --runs-root "D:/BA-TOS-RUNS" \
  --cache-root "D:/BA-TOS-CACHE"
```
