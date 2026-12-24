REVIEW RECORD AND COMPUTATIONAL CHECKS: ARABIC DEPRESSION DETECTION (v1.2)
Supporting record for the critical review of dataset provenance, label construction, methods and evaluation.

1. MASTER_REGISTER_UNIFIED.csv
   One row for each of the 2,387 unique records: identifier (S01-S35 core studies, SP01-SP08 supporting documents, EX0001-EX2346 excluded records (EX0981 and EX0985 are not excluded records: they were included after first-pass screening and are S35 and SP08)), role, disposition, year, title, authors, DOI, the databases that returned the record and the other methods that returned it. A record present in a database export is attributed to the database.

2. SEARCH_ROW_COUNTS.csv
   Rows returned by each source before de-duplication (databases 2,555; other methods 313).

3. recompute_final_counts.py
   Recomputes the counts of the selection flow (Figure 2 and Table B2 of the paper) from files 1 and 2: 2,868 identified; 480 duplicates; 1 row not identifiable; 2,387 unique; 1,373 first-pass exclusions; 924 manual exclusions; 90 sought (2 not retrieved, 3 related reports, 85 assessed; 42 excluded, 43 included).
   Run   : python3 -I recompute_final_counts.py .
   Output: recompute_output.txt (ends with ALL CHECKS PASS). The Elicit flag count equals the 36 distinct cited papers.

4. sampling/ (the three sample checks of the screening and extraction, Table IV of the paper)
   The review protocol as applied, written after the search and screening, is deposited at Zenodo (doi:10.5281/zenodo.24835573).
   The two files whose names begin with sample60_original are the sampling script of the 60-record sample and the script that builds its reviewer sheet.
   sample89_original_sampling_script.py is the sampling script of the 89-record sample; sample89_sampling_metadata.json is the metadata file it writes; sampling_frame_rederivation.py re-derives the frame sizes (763 of 770 and 49 of 80; 680 and 29).
   sample60_reproduce.py and sample89_reproduce.py are the scripts of the two samples.
   sample_d1_build.py and sample_d1_analysis.py are the sampling and analysis scripts of the third check (200 first-pass exclusions and 20 core controls; random state 20261204; the metadata file sample_d1_sampling_metadata.json records the SHA-256 of the register used); the blinded sheet, the reviewer's returned sheet, the key and the analysis output are included.
   In the scripts that read input files, the folders are written as the placeholders INPUT_DIR/ and OUTPUT_DIR; the reproduce scripts and sampling_frame_rederivation.py take the input folder as an argument (see the first lines of each script). The input workbooks (the register workbook, the Scopus and OpenAlex exports and the reviewer sheets) are not part of this deposit. The reviewer key of the 89-record sample is not included.

5. verification/pdf_numbers_part*.csv
   Numbers checked in the source PDFs: study, source file, number, found in the text layer (yes/no), found by OCR (yes/no), status. Method: the text layer (pdftotext) and OCR (tesseract) were both run on the PDF; the first two files record the result for the whole PDF and do not record the page or table of a number, which is recorded in the part-3 file (SP07) and in the part-4 file (S35 and SP08, with the PDF page of each number). A number is called OCR-verified only where the OCR column says yes.

6. table_S4.1_numbers_verification.csv
   The 198 numbers printed in the study-level extraction (Appendix A of the paper; values as printed), checked against the source PDFs: study, source file, number, found in the text layer, found by OCR, checked on the page image, status. Numbers of three digits or fewer are marked as weak evidence when found only as a text match; sums, means or recomputed values made for the review are marked as not printed in the PDF.

7. audit/
   The record-level screening files of the PubMed search (97 distinct records) and of the PsycINFO search (94 exported records) and the ledger of the 88 reports sought. They are not needed to run the recount.

8. protocol/
   The review protocol as applied (review_protocol_as_applied.pdf), with its LaTeX source and the two inputs the source needs to compile (searchlog_block.tex and figures/elicit_q_ar.pdf). It is also deposited separately at doi:10.5281/zenodo.24835573.

9. CHECKSUMS_SHA256.txt
   SHA-256 of every other file in this deposit. Check with: sha256sum -c CHECKSUMS_SHA256.txt

This deposit contains no dataset text and no code that handles dataset files. The datasets are not redistributed; each is available from the source cited in the paper (Appendix C, Table C1). The scripts that compute the dataset statistics and file comparisons of Section 4.3 are held by the authors and are available from the corresponding author on request.

AraDepSu: the AraDepSu text, text hashes and tweet or user identifiers are not included in this package. The dataset is available from its authors on request (Hassib et al., 2022).
