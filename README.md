# Review record: Arabic depression detection from social media text

Supporting files for a critical review of how Arabic datasets for depression
detection are built, labelled and evaluated.

**Authors:** Aldaw Hussien and Bassam Alkindy, Department of Computer Science,
Mustansiriyah University, Baghdad

## Contents

| File or folder | What it holds |
|---|---|
| `MASTER_REGISTER_UNIFIED.csv` | One row for each of the 2,387 unique records: 35 core studies (S), 8 supporting documents (SP) and 2,344 excluded records (EX), with title, authors, year, DOI and the sources that returned it |
| `SEARCH_ROW_COUNTS.csv` | Rows returned by each source before duplicates were removed (databases 2,555; other methods 313) |
| `recompute_final_counts.py` | Recomputes the counts of the selection flow from the two files above |
| `recompute_output.txt` | The output of that script |
| `sampling/` | Scripts, metadata and results of the three external sample checks |
| `verification/` | Numbers checked against the source PDFs, in the text layer and by OCR |

EX0981 and EX0985 are not used as excluded records: after full-text reading they
were included as S35 and SP08.

## Run the recount

It needs Python 3 and no other package:

```
python3 recompute_final_counts.py .
```

The last line should read `ALL CHECKS PASS`.

## Sampling scripts

The third check (220 titles) is complete here: the blinded sheet, the returned
sheet, the key and the scripts. To recompute its agreement (needs `openpyxl`):

```
python3 sampling/sample_d1_analysis.py sampling/sample_d1_third_reviewer_returned.xlsx sampling/sample_d1_key.xlsx
```

The input workbooks of the 60-record and 89-record checks are not included, so
their scripts document the procedure but cannot be run from this repository alone.
Folder names appear in them as the placeholders `INPUT_DIR/` and `OUTPUT_DIR`.

## What is not included

There is no dataset text here, and no code that handles dataset files. Each
dataset is available from its own authors or from the source cited in the review.

## Citation

Hussien, A., & Alkindy, B. (2026). *Review Record and Computational Checks: Arabic
Depression Detection from Social Media Text* (v1.1) [Dataset]. Zenodo.
https://doi.org/10.5281/zenodo.24916885

## License

[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
