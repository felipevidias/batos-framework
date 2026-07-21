# Unified BA-TOS architecture

There is one public method: **BA-TOS**.

Historical LS and LS-AUTO behavior becomes internal adaptive refinement.

## Python

```python
import batos
labels = batos.segment("volume.tif", preset="paper", backend="auto")
```

## CLI

```bash
batos segment volume.tif -o labels.tif
```

## Backends

- `auto`: prefer Higra, otherwise native;
- `native`: current implementation;
- `higra`: require Higra.

Do not make Higra the scientific default until native/Higra regression equivalence is established.
