# Modelling (Italian) Film Data

Computational work on the geography of film synopses: which places films name when they
present themselves, at what scale, and how insistently.

| | |
|---|---|
| **[`aiucd-2026/`](aiucd-2026/)** | **Published, frozen.** Mapping *where* and *how* Italian cinema situates itself. The figures here are the ones in print — do not regenerate. |
| **[`dh-2027/`](dh-2027/)** | **Active.** Asking *how much*: `LocIndex`, an index of locality tested on three corpora. Start at [`dh-2027/README.md`](dh-2027/README.md). |

> Savi, Alberto, and Luca Giovannini (2026). "Una proposta di approccio computazionale alle
> geografie del cinema italiano." In *AIUCD 2026 Book of Abstracts*. Università di Cagliari.
> https://amsacta.unibo.it/id/eprint/8980/1/AIUCD_2026_ATTI_DEFINITIVO.pdf

No corpus data is tracked: 1.9 GB of raw inputs, all downloadable or regenerable
([`dh-2027/data/README.md`](dh-2027/data/README.md) says where each comes from). The
*processed* corpora **are** tracked, so the index recomputes straight after cloning:

```bash
cd dh-2027 && pip install -r requirements.txt && python src/coefficient.py
```

Licence CC-BY-SA; third-party corpora keep their own.
