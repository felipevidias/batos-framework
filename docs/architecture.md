# Arquitetura do BA-TOS Framework

## Objetivo

O framework separa o método científico em componentes testáveis, rastreáveis e substituíveis. A implementação histórica permanece disponível como referência de regressão, enquanto o código novo é organizado como biblioteca Python e conjunto de CLIs.

## Fluxo principal

```mermaid
flowchart TD
    A[Volume micro-CT] --> B[Leitura e normalização]
    B --> C[Flattening de iluminação]
    C --> D[Tree of Shapes 3D]
    D --> E[Seleção autodual de candidatos]
    E --> F[Rejeição boundary-aware]
    F --> G[Refinamento geométrico e fotométrico]
    G --> H[Marcadores BA-TOS]
    H --> I[Watershed 3D]
    I --> J[Filtro por volume]
    J --> K[BA-TOS-LS]
    K --> L[BA-TOS-LS-AUTO]
    L --> M[Avaliação e relatórios]
```

## Pacotes

```text
src/batos/
├── io/                 leitura e escrita de volumes
├── preprocessing/      normalização e flattening
├── trees/              Tree of Shapes e candidatos autoduais
├── markers/            background rejection e refinamento
├── segmentation/       watershed 3D
├── postprocessing/     filtros, local split e LS-AUTO
├── evaluation/         IoU, pareamento Húngaro e métricas
├── cli/                interfaces de linha de comando
├── experiments/        ablação, sensibilidade e benchmark
└── analysis/           confiança e erros estruturais
```

## Princípios de projeto

1. Cada estágio recebe arrays ou caminhos explicitamente.
2. Cada estágio possui configuração serializável.
3. Resultados intermediários podem ser preservados.
4. Testes de regressão verificam equivalência com o código histórico.
5. Experimentos reais são definidos por manifests e arquivos YAML.
6. Dados volumosos ficam fora do repositório.
7. Toda execução científica gera manifesto, parâmetros, métricas e logs.

## Contratos dos volumes

- ordem dos eixos: `Z, Y, X`;
- intensidade: preferencialmente `uint8` após normalização;
- máscaras binárias: `uint8`, valores `0` e `255`;
- rótulos: `uint16` ou `uint32`;
- fundo: rótulo `0`;
- instâncias: IDs positivos.

## Pontos de extensão

- seleção multiescala de candidatos;
- confiança calibrada por instância;
- parâmetros derivados do voxel spacing;
- reconciliação de rótulos entre tiles;
- grafo de contatos;
- tracking 3D+t;
- módulo híbrido morfologia + aprendizado de máquina.
