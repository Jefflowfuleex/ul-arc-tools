# UL ARC Tools

Free, local research-quality utilities: lightweight checks for tabular inputs, reference metadata and terminology.

**Research reproducibility, without sending your files to a cloud service.**

| Tool | What it checks | What it does not do |
| --- | --- | --- |
| Workbook preflight | Gene / LogFC columns, missing and duplicate identifiers, numeric values, SHA-256 | GSEA, statistical inference, gene identifier normalization |
| Reference checker | Supplied citation metadata, DOI syntax, duplicate DOI strings | DOI resolution, source authenticity, evidence or retraction checks |
| Terminology checker | Literal glossary matches and review suggestions | Translation, scientific meaning, automatic replacement |

## Quick start

Use Python 3.12 or later. For spreadsheet checks, install the pinned openpyxl dependency in a clean virtual environment if it is not already installed. The other checks use the standard library.

```sh
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -v
python -B research_checks.py --help
```

Input files stay local. Use trusted, stable files only; this is not a sandbox for untrusted documents. Do not commit or upload sensitive research or patient data. Output contains metadata or supplied citation/terminology strings, so review before sharing.

### Workbook preflight

```sh
python -B research_checks.py preflight worksheet.xlsx
```

One worksheet with exact headers `Gene,LogFC`; up to 20,000 rows. A SHA-256 digest identifies the inspected workbook. `REVIEW` means structural checks passed, not scientific approval. `HOLD` indicates errors; `REVIEW_NUMERIC_TEXT` requests manual review of numeric strings.

### Citation metadata

```sh
python -B research_checks.py references references.csv
```

CSV header: `authors,title,journal,year,volume,pages,doi` (up to 200 rows). This formats provided metadata and flags malformed DOI syntax or duplicates. It does not query Crossref, PubMed, or any other database.

### Terminology

```sh
python -B research_checks.py terms manuscript.txt glossary.csv
```

Glossary CSV header: `variant,preferred`; up to 200 entries. Text limit: 20,000 characters. Suggestions have zero-based, end-exclusive offsets; no edits occur. All matches require review.

## Related public research tools

- [File Check](https://github.com/Jefflowfuleex/hcos-file-check) — independent SHA-256 file comparison utility; linked, not bundled.
- [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) — independent upstream project; linked, not bundled.

## 中文简介

这是一组本地科研质量检查工具，提供基因表达表格预检、文献元数据格式检查与术语一致性检查。无需付费模型、GPU 或云服务。检查通过不代表科学结论有效，也不替代科研人员的独立审核。

## Scope and license

MIT for the original tools and documentation in this repository. The only optional external runtime dependency is openpyxl, installed separately under its own license. Third-party linked repositories retain their own terms. This standalone edition contains no customer data, proprietary discovery engine or commercial service orchestration.

Not for clinical use. No claims of verified citations, scientific validity, or automated final research delivery.
