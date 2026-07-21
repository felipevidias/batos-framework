# Checklist de reprodução dos experimentos

## Antes de iniciar

- [ ] Branch correta.
- [ ] `git status` limpo.
- [ ] Commit registrado.
- [ ] Ambiente virtual ativo.
- [ ] `pytest -q` passou.
- [ ] `ruff check .` passou.
- [ ] Dados verificados por hash.
- [ ] Voxel spacing registrado.
- [ ] Manifest validado.
- [ ] Configuração congelada.
- [ ] Pasta de saída vazia ou versionada.

## Protocolo de dados

- [ ] Desenvolvimento, validação e teste separados.
- [ ] Teste não usado para ajuste.
- [ ] Mesmo ground truth para todos os métodos.
- [ ] Mesmas regras de borda.
- [ ] Mesmo mínimo de área do GT.
- [ ] Mesmos limiares de IoU.
- [ ] Resultados por crop e por scan.

## Métodos mínimos

- [ ] Macke.
- [ ] Otsu + distance watershed.
- [ ] BA-TOS.
- [ ] BA-TOS-LS.
- [ ] BA-TOS-LS-AUTO.
- [ ] BA-TOS++.
- [ ] Baseline de IA quando aplicável.

## Métricas

- [ ] IoU 0.25.
- [ ] IoU 0.50.
- [ ] IoU 0.75.
- [ ] Precisão.
- [ ] Recall.
- [ ] F1.
- [ ] Splits.
- [ ] Merges.
- [ ] Missed.
- [ ] Spurious.
- [ ] Tempo.
- [ ] Pico de RAM.

## Depois da execução

- [ ] Manifesto de execução gerado.
- [ ] Configuração copiada para a pasta do experimento.
- [ ] Logs preservados.
- [ ] Arquivos de métricas preservados.
- [ ] Figuras qualitativas geradas.
- [ ] Falhas documentadas.
- [ ] Resultados agregados.
- [ ] Testes estatísticos executados.
- [ ] Commit e tag associados.
