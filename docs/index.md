# field-kit

**Offline field survey form and merge tool for collecting missing building fields, with provenance kept.**

<p align="center"><img src="_static/img/survey_sync_merge.gif" alt="Survey, sync and merge (SYNTHETIC data)" width="720"></p>

<p align="center"><em>SYNTHETIC data. Illustrative only.</em></p>

field-kit is two small things. A generator writes one self-contained HTML form that works with no network, so a surveyor can enter missing building fields on site. A merge command folds the exported survey into a `koinon-schema` inventory, tags what the surveyor observed as `MEASURED`, keeps the prior value in `field_history`, and writes a conflict record instead of picking a winner when two `MEASURED` values disagree.

It is not a structural assessment tool. It issues no safety or occupancy verdict, stores no photos and no personal data, and needs no Phylas product, account or data.

## Where to go

| If you want to | Read |
|---|---|
| Install and run the first merge | [Getting started](getting-started.md) |
| Learn by doing, with real executed output | [Tutorials](tutorials/01-build-the-form.ipynb) |
| Do one specific job | [How-to guides](howto/collect-and-export.md) |
| Know exactly what the merge does, and why | [Merge rules](theory/merge-rules.md), [Provenance](theory/provenance.md), [Properties](theory/properties.md) |
| Look up a function, class or flag | [API reference](reference/index.md) |
| See the pieces and the design reasoning | [Architecture](architecture.md), [Design notes](design-notes.md) |
| See real figures from real runs | [Gallery](gallery.md) |
| Know how it is tested, and what it cannot do | [Verification](verification.md), [Limitations](limitations.md) |
| Quick answers and vocabulary | [FAQ](faq.md), [Glossary](glossary.md) |

## Status

Alpha (v0.1.1). The form, merge and CLI are implemented and tested on SYNTHETIC data. The tool has not been validated on a real field campaign; see [Limitations](limitations.md).
