# Seeded draft

`paper.tex` is a two-page paper about an invented system, written to be wrong in 26
known ways. Its authors, institution and results are fictional. Use it to see what the
scripts report and what they leave to a reader.

`CALL.txt` holds the submission rules it is supposed to meet. `paper.pdf` was built from
the sources as they are.

```bash
python3 scripts/check_all.py examples/seeded-draft/paper.tex --pdf examples/seeded-draft/paper.pdf \
        --bib examples/seeded-draft/refs.bib --out review/ --max-pages 1 --paper letter --anonymous
```

## The defects

The last column names the script that reports the defect, or the audit in
`references/audit.md` in which a reader finds it.

| # | Class | Defect | Found by |
|---|---|---|---|
| 1 | rule | A4 pages (`a4paper`); the call requires US Letter | check_format |
| 2 | rule | 2 pages; the call allows 1 | check_format |
| 3 | rule | author block names the author; review is double-blind | check_format |
| 4 | rule | acknowledgement names the supervisor and institution | check_format |
| 5 | rule | table caption below the table | check_format |
| 6 | weakness | vertical rules and `\hline` in the table | check_format (WARN) |
| 7 | inaccuracy | Fig. 1 is never referred to, and is an empty box | check_format |
| 8 | inaccuracy | `Table ??` and `Fig. ??`: two references to labels that do not exist | check_format |
| 9 | weakness | "[1] show that": a citation opening a sentence as its subject | check_format (WARN) |
| 10 | weakness | five citations without `~` | check_format (WARN) |
| 11 | inaccuracy | 96.3 ± 3.2 cannot be a mean of 3 runs of 10 episodes | numbers audit |
| 12 | inaccuracy | 90.0 ± 3.5: no three per-run rates give this standard deviation | numbers audit |
| 13 | inaccuracy | "by 12.4 points": the table gives 71.2 − 63.5 = 7.7 | results audit |
| 14 | inaccuracy | "highest hit rate on all three workloads": ARC is higher on Zipf | results audit |
| 15 | inaccuracy | "the fastest policy": it has the highest latency in every row | results audit |
| 16 | inaccuracy | abstract says four workloads; the evaluation has three | numbers audit |
| 17 | inaccuracy | Adam cited twice under two keys | check_citations |
| 18 | weakness | Adam cited as an arXiv preprint although it appeared at ICLR 2015 | check_citations |
| 19 | inaccuracy | reference [2] has no year | check_citations |
| 20 | inaccuracy | "we also measure the generalization ability": no such measurement is reported | results audit |
| 21 | weakness | "caused ... because the network understands": no ablation supports it | wording checklist |
| 22 | weakness | "amazing", "clearly", "state-of-the-art", "the best eviction policy", "should be deployed" | wording checklist |
| 23 | weakness | no limitations are stated | reading the paper |
| 24 | weakness | related work is a list with no gap; LeCaR and TinyLFU are uncited | reading the paper |
| 25 | weakness | no contribution statement; the abstract reports no numbers | reading the paper |
| 26 | weakness | LRU, ARC, LFU, TTL and CDN are never expanded | check_format |
