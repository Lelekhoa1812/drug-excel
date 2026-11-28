# Training data

`drugs.txt` is a list of public drug names, one a–z name per line.
Each name is 4–20 letters. Salt words and dosage forms are removed.
Training names come from ingredient fields, RxNorm IN/PIN/BN, and approved brand names.
A name that appears only as a listing brand or an NSDE product code is left out.
The file is a name list. It is not a treatment recommendation.

Source records read: 1,572,542.
Unique names kept: 12,022.

Raw archives are downloaded to `data/raw/` and are not committed.
Narrative label text is not stored.

- `openfda_ndc`: 138,803 records, 9,267 names. CC0 1.0. https://download.open.fda.gov/drug/ndc/drug-ndc-0001-of-0001.json.zip
- `openfda_orangebook`: 48,990 records, 5,841 names. CC0 1.0. https://download.open.fda.gov/drug/orangebook/drug-orangebook-0001-of-0001.json.zip
- `openfda_drugsfda`: 29,491 records, 6,887 names. CC0 1.0. https://download.open.fda.gov/drug/drugsfda/drug-drugsfda-0001-of-0001.json.zip
- `openfda_label_names`: 265,130 records, 7,985 names. CC0 1.0 name fields only; label prose not stored. https://open.fda.gov/apis/drug/label/
- `fda_ndc_product`: 117,094 records, 8,483 names. U.S. government work. https://www.accessdata.fda.gov/cder/ndctext.zip
- `fda_orange_book`: 48,990 records, 5,840 names. U.S. government work. https://www.fda.gov/media/76860/download
- `fda_nsde`: 673,891 records, 14,826 names. U.S. government work. https://download.open.fda.gov/Comprehensive_NDC_SPL_Data_Elements_File.zip
- `rxnorm_prescribe`: 247,388 records, 6,404 names. NLM RxNorm prescribable content, SAB=RXNORM, TTY in IN PIN BN. https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip
- `ema_medicines`: 2,765 records, 3,194 names. EMA, redistribution with acknowledgement. https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx

openFDA data is CC0 1.0. Requested credit: Data provided by the U.S. Food and Drug Administration (https://open.fda.gov).
FDA website files are U.S. government works.
RxNorm prescribable strings with SAB=RXNORM are NLM normalised names. Courtesy of the U.S. National Library of Medicine.
Only term types IN, PIN, and BN are kept. The RxNorm RRF file is not committed.
EMA medicine names are included with this acknowledgement: Source: European Medicines Agency.
Brand names remain trademarks of their owners.

## Symptom pairs

`pairs.tsv` is a keyword phrase, a generic name, and a count.
The phrase is a symptom word or a short symptom pair such as "sore throat".
It is not a copied indication sentence.
The count is how many openFDA label records contained that keyword with that generic name.

Source records read: 265,130 drug labels.
Pairs kept: see `symptom_manifest.json`.

Fields read: `indications_and_usage`, `purpose`, and `openfda.generic_name`.
Dosing, warning, and administration fields are not read.
The label sentence is not written to disk.
openFDA drug labels are CC0 1.0. https://open.fda.gov/license/

A name on the controlled-substance exclusion list in `src/symptoms.py` is not a training target.
The pair file is not a diagnosis, a dose, or a treatment.
