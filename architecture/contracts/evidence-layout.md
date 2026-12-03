# Evidence layout

Normative for the evidence tree, filenames, sanitisation and soft removal. Source: D-10, D-13.

## Tree

```
<EvidenceRoot>/
  <ProjectCode>/
    <SATReportCode>/
      <SectionNo>_<SectionName>/
        <FormNo>_<FormName>/
          _FormEvidence/
            Site/
            SCADA/
          <SubFormNo>_<SubFormName>/          (only if sub-forms exist)
            <ItemNo>_<Tag>/
              Site/
              SCADA/
              _Removed/
          _Removed/
            <ItemNo>_<Tag>/                   (a removed item folder moves here)
              Site/
              SCADA/
```

- `<EvidenceRoot>` is a Hub configuration constant (e.g. `data/evidence`).
- `Site/` and `SCADA/` keep the two evidence types apart.
- `_FormEvidence/` holds both types when the evidence rule is bound to the form level (O-03).
- `_Removed/` sits in the nearest folder that can hold it: an item's folder, or the form folder for a removed item folder, or the form folder for removed form-level files.

## Filename

```
S<section>-F<form>-<item>_<tag>_<TYPE>_<yyyyMMdd-HHmmss>_<sha256-first-8>.<ext>
```

- `<section>` is the section number as configured, zero padded to two digits (`3` → `03`); dots are kept when the number carries them. The same padding applies to the `<SectionNo>_<SectionName>` folder.
- `<form>` is the form number as configured (`3.2`); an item under a sub-form uses the sub-form number (`3.3.1`).
- `<item>` is the item number as configured (`012`).
- `<tag>` is the instrument tag or item short name, sanitised.
- `<TYPE>` is `SITE` or `SCADA`.
- Timestamp is local site time at capture/attach.
- `sha256-first-8` is the first 8 hex characters of the file's SHA-256; it stops overwrites.
- `<ext>` is the original extension, lowercased.

Example:

```
PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/012_PT-101/Site/S03-F3.2-012_PT-101_SITE_20261202-143000_a1b2c3d4.jpg
```

Form-level evidence drops the item part:

```
PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/_FormEvidence/SCADA/S03-F3.2_SCADA_20261202-150500_9c8d7e6f.png
```

## Sanitisation

- ASCII only: letters, digits, `-`, `_`, `.`.
- No spaces; replace with `_`.
- No Windows-reserved characters: `< > : " / \ | ? *`.
- No Windows-reserved names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`).
- Each path segment is capped at 80 characters; overflow is truncated and the hash suffix still disambiguates.
- The full path is validated against this rule before any file is written; a failure returns `validation_error` with the offending segment.

## Soft removal

- Removing an evidence file: metadata row marked `removed_at`/`removed_by`; the file moves to the nearest `_Removed/` folder under its current location.
- Removing a test item: its whole folder moves to `<FormNo>_<FormName>/_Removed/<ItemNo>_<Tag>/`, preserving the `Site/` and `SCADA/` subfolders.
- Nothing is ever deleted from disk in R1 (D-10).

## Metadata retained per file (the `evidence` row)

`id`, project code and SAT report code, associated section/form/sub-form/item, category (`site`/`scada`), capturing or uploading engineer, capture time where available, `sha256`, `mime`, `bytes`, `path`, `filename`, `removed_at`, `removed_by`.

The relation between the file and its SAT record is kept in the row, independent of the filename or physical path (WBS R1.29.11).
