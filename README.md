# UL ARC Tools

**Catch inconsistent terms, duplicate DOI entries and workbook formatting errors before you share a draft.** Three local Python checks return JSON for human review. No uploads, model accounts or GPU required.

[Try the bilingual example](#try-the-bilingual-example) · [Read the source](research_checks.py) · [Contribute a test case](#try-a-pilot-or-contribute) · [中文简介](#中文简介)

![English excerpt with two suggested edits at offsets 7–13 and 21–29.](assets/term-offsets.svg)

## Try the bilingual example

With Python 3.12 or later, run this command from the repository folder. The terminology check uses only the standard library.

```sh
python -B research_checks.py terms examples/notice.txt examples/glossary.csv
```

The [invented notice](examples/notice.txt) reads “Please log-in to the helpdesk.” and “请登陆服务台。” The [example glossary](examples/glossary.csv) produces **three suggestions across two languages**.

| Text found | Glossary preference | Start | End |
| --- | --- | ---: | ---: |
| `log-in` | `log in` | 7 | 13 |
| `helpdesk` | `help desk` | 21 | 29 |
| `登陆` | `登录` | 32 | 34 |

Offsets count characters from zero and exclude the end position. For example, `text[7:13]` selects `log-in`. The tool matches literal, case-sensitive terms and leaves the document unchanged. Review each suggestion in context.

## Choose a check

| Command | Input | What to review |
| --- | --- | --- |
| `terms` | UTF-8 text, 1–20,000 characters, plus a CSV with up to 200 glossary entries | Matching phrases and their positions. Translation, meaning and final edits stay with the reviewer. |
| `references` | CSV with up to 200 supplied references | Formatted citations, duplicate DOI rows and invalid DOI or year formats. No external database lookup. |
| `preflight` | One trusted worksheet, exact headers `Gene,LogFC`, up to 20,000 data rows | Missing or duplicate identifiers, numeric values and the workbook SHA-256. No identifier normalization, GSEA or statistical inference. |

### Review a document

Use the exact CSV column names and order shown below. Save both CSVs as UTF-8.

| File | Header |
| --- | --- |
| `glossary.csv` | `variant,preferred` |
| `references.csv` | `authors,title,journal,year,volume,pages,doi` |

```sh
python -B research_checks.py terms manuscript.txt glossary.csv
python -B research_checks.py references references.csv
```

The reference checker can flag a repeated DOI even when one entry uses a DOI URL. A correctly formatted DOI still needs a separate check for existence, source authenticity, retractions and support for the claim.

### Workbook support and tests

Only the workbook check and the full [test suite](tests/test_checks.py) need the pinned `openpyxl` dependency. Use a clean virtual environment for installation.

```sh
python -m pip install -r requirements.txt
python -B research_checks.py --help
python -B -m unittest discover -s tests -v
```

For reference and workbook checks, `HOLD` means there are issues to resolve. `REVIEW_NUMERIC_TEXT` flags numbers stored as text in a workbook. `REVIEW` indicates that the structural checks passed. Scientific assessment remains separate.

## Try a pilot or contribute

Give two reviewers the same invented notice and glossary. Ask which suggestions they would accept and which need more context. [Open an issue](https://github.com/Jefflowfuleex/ul-arc-tools/issues/new) with one example, your Python version, the expected result and what the tool returned. A small regression test for a missed or unexpected match makes a useful first pull request.

Use trusted, stable local files only. The tools do not sandbox untrusted documents. Output can include metadata, citation text and glossary terms. **Never upload or commit patient records, confidential research or private drafts.** Use invented examples in issues and pull requests.

Maintainer contact · [Jeff Low](https://github.com/Jefflowfuleex) · [Release notes](RELEASE.md) · [MIT license](LICENSE)

## Related public tools

- [File Check](https://github.com/Jefflowfuleex/hcos-file-check) compares local copies by size and SHA-256.
- [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) is an independent upstream project.

Both projects are linked separately and retain their own terms.

## 中文简介

这是一组本地科研质量检查工具，提供基因表达表格预检、文献元数据格式检查与术语一致性检查。无需付费模型、GPU 或云服务。检查通过不代表科学结论有效，也不替代科研人员的独立审核。

运行上方的双语示例，查看三处术语建议及其在原文中的位置。工具不会自动改写文本。欢迎用虚构的短句和术语表提交反馈，请勿上传真实稿件、患者资料或保密数据。

## Scope and license

The [MIT license](LICENSE) covers the original tools and documentation in this repository. The optional runtime dependency `openpyxl` is installed separately under its own license. This standalone edition contains no customer data, proprietary discovery engine or commercial service orchestration.

Not for clinical use. These checks do not verify citations, establish scientific validity or automate final research delivery.
