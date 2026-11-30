# PROCEDURE: HPM Contingency Workflow — Embedding Metadata Without HPM

## D R A F T

**Last updated:** 2026-11-30 1112 CST
**Audience:** HSTL archivists and photo processors
**Applies to:** HPM (HSTL Photo Metadata Framework) v1.9.x pipeline
**Status:** Contingency procedure. To be used if or when HPM cannot be run.

---

## Contents

1. [Purpose](#1-purpose)
2. [How HPM Works](#2-how-hpm-works)
3. [Choose a Path: CLI or GUI](#3-choose-a-path-cli-or-gui)
4. [Prepare Now, Before You Need This](#4-prepare-now-before-you-need-this)
5. [Reference: Field Mapping](#5-reference-field-mapping)
6. [Reference: Date Rules](#6-reference-date-rules)
7. [Set Up the Batch Folder](#7-set-up-the-batch-folder)
8. [Step 1 — Excel Spreadsheet Preparation](#step-1--excel-spreadsheet-preparation)
9. [Step 2 — CSV Conversion](#step-2--csv-conversion)
10. [Step 3 — Unicode Filtering (Mojibake Repair)](#step-3--unicode-filtering-mojibake-repair)
11. [Step 4 — TIFF Bit-Depth Conversion](#step-4--tiff-bit-depth-conversion)
12. [Step 5 — Metadata Embedding](#step-5--metadata-embedding)
13. [Step 6 — JPEG Conversion](#step-6--jpeg-conversion)
14. [Step 7 — JPEG Resizing](#step-7--jpeg-resizing)
15. [Step 8 — Watermarking](#step-8--watermarking)
16. [Final Delivery Package](#final-delivery-package)
17. [Quality Control Checklist](#quality-control-checklist)
18. [Troubleshooting](#troubleshooting)
19. [Appendix A — Batch Log Template](#appendix-a--batch-log-template)

---

## 1. Purpose

HPM automates the work of turning raw TIFF scans and a cataloging spreadsheet into
metadata-embedded TIFFs and watermarked JPEGs. HPM needs several things to run:

- A Windows PC that is allowed to run `HPM.exe` or Python
- Python libraries such as PyQt6, pandas, openpyxl, Pillow, ftfy, and PyExifTool
- ExifTool (`exiftool.exe`)
- The HSTL cataloging spreadsheet template, with its `HST - DRUPAL FIELDS` mapping row

Any of these can stop being available. A network security policy might block Python or
unsigned executables. A library update might break HPM. HSTL or NARA policy might change
in a way that rules out HPM. This document lets archivists and photo processors produce the **same deliverables
by hand or with simple scripts** if that happens.

It has a second purpose: each step below begins with **"What HPM does"**, a plain
description of what the software does at that step. Read in order, these sections are
a complete description of the HPM pipeline.

> **Rule of thumb:** If HPM is available, use HPM. This procedure is slower and more
> prone to error. It exists so that work can continue, not to replace HPM.

---

## 2. How HPM Works

HPM processes one **batch** at a time: one spreadsheet plus the TIFF scans it
describes. Each image is matched to its spreadsheet row by **Accession Number**. The
TIFF file name, minus the extension, must equal the Accession Number exactly. For
example, the TIFF for Accession Number `59-72-43` must be named `59-72-43.tif`.

```
 Excel spreadsheet ──► [1] Validate ──► [2] Map to IPTC CSV ──► [3] Fix encoding
                                                                      │
 Raw TIFF scans ─────► [4] 16-bit → 8-bit ──► [5] Embed IPTC metadata ◄┘
                                                    │
                                                    ▼
                         [6] TIFF → JPEG ──► [7] Resize ≤800px ──► [8] Watermark restricted
                                                                       │
                              Delivery: processed TIFFs + final JPEGs ◄┘
```

| Step | Name | Input | Output |
|------|------|-------|--------|
| 1 | Excel Spreadsheet Preparation | Cataloging `.xlsx` | `input\spreadsheet\` copy |
| 2 | CSV Conversion | Spreadsheet | `output\csv\export.csv` (IPTC column names) |
| 3 | Unicode Filtering | `export.csv` | `export.csv` with encoding repaired |
| 4 | TIFF Conversion | `input\tiff\*.tif` | Same files, 8-bit, **overwritten in place** |
| 5 | Metadata Embedding | `export.csv` + `input\tiff\` | `output\tiff_processed\*.tif` |
| 6 | JPEG Conversion | `output\tiff_processed\` | `output\jpeg\*.jpg` |
| 7 | JPEG Resizing | `output\jpeg\` | `output\jpeg_resized\*.jpg` (fits 800×800) |
| 8 | Watermarking | `output\jpeg_resized\` | `output\jpeg_watermarked\*.jpg` |
| — | Delivery | `tiff_processed`, `jpeg_watermarked` | `delivery\tiff_delivery\`, `delivery\jpeg_delivery\` |

---

## 3. Choose a Path: CLI or GUI

Every step below gives two methods.

| | **Path A — Semi-automated (CLI)** | **Path B — Manual (GUI)** |
|---|---|---|
| Best for | Batches of more than ~20 images | Small batches, or when command-line tools are blocked |
| Tools | Excel, PowerShell, **ExifTool**, **ImageMagick** | Excel, Notepad, **Adobe Bridge/Photoshop** or **XnView MP**, **IrfanView** (optional) |
| Python needed? | No | No |
| Speed | Minutes per batch | About 1–3 minutes per image |
| Risk | Typing errors in commands | Typing errors in fields; skipped images |

You can mix the two paths. For example, you can build the CSV in Excel (GUI), embed
metadata with ExifTool (CLI), and convert images in Photoshop (GUI).

### Tool summary

| Tool | Used in steps | Notes |
|------|---------------|-------|
| Microsoft Excel | 1, 2, 3 | Must be able to save as **CSV UTF-8** |
| Windows PowerShell 5.1 or 7 | A: 3–8 | Built into Windows |
| ExifTool | A: 4–8 (B: verification) | Single `.exe` from <https://exiftool.org>. HPM ships a copy in `Framework\tools\exiftool.exe`. |
| ImageMagick 7 (`magick.exe`) | A: 4, 6, 7, 8 | <https://imagemagick.org>. The portable ZIP needs no installation. |
| Adobe Bridge / Photoshop | B: 4–8 | Bridge **File Info** edits IPTC; Photoshop handles conversion, resizing, and watermarking. |
| XnView MP | B: 5, 6, 7 | Free. Edits IPTC-IIM fields directly and batch converts. |
| IrfanView | B: 6, 7, 8 | Free. Batch convert, resize, and watermark. JPEG only for IPTC editing. |

---

## 4. Prepare Now, Before You Need This

A contingency plan only works if the tools are already approved and in hand. Do these
things while HPM still works:

- [ ] Ask IT to approve **ExifTool**, **ImageMagick**, and at least one GUI tool
      (Bridge/Photoshop or XnView MP) separately from HPM. That way, a policy change
      that targets Python will not remove them too.
- [ ] Save offline copies of the installers and portable ZIPs on an HSTL network share.
- [ ] Save a copy of `Copyright_Watermark.png` (from `Framework\gui\`) on the same
      share. Step 8 needs it.
- [ ] Save a copy of this document, printed or as a PDF, with the tools.
- [ ] **Practice run:** Process a small test batch with this procedure, then compare
      the results to HPM output for the same batch. Section [QC](#quality-control-checklist)
      explains how to compare.

---

## 5. Reference: Field Mapping

HPM decides which spreadsheet column fills which IPTC field by looking for the row
whose first cell (column A) contains **`HST - DRUPAL FIELDS`**. In the current template
that is **Excel row 4**. The labels in that row are the only ones that matter for
mapping.

| Mapping-row label (row 4) | Column in current template* | IPTC field written | Adobe File Info label | XnView MP / IIM label |
|---|---|---|---|---|
| `Accession Number` | AJ | **ObjectName** (2:05) | *Title* | Object Name |
| `Title` | F | **Headline** (2:105) | *Headline* | Headline |
| `Scopenote` | AM | **Caption-Abstract** (2:120) | *Description* | Caption |
| `Related Collection` | AU | **Source** (2:115) | *Source* | Source |
| `Source Photographer` | AN | **By-line** (2:80) | *Creator* | By-line |
| `Institutional Creator` | AO | **By-lineTitle** (2:85) | *Creator: Job Title* | By-line Title |
| `Restrictions` | T | **CopyrightNotice** (2:116) | *Copyright Notice* | Copyright Notice |
| Month / Day / Year (production date) | X / Y / Z | **DateCreated** (2:55) | *Date Created* | Date Created |
| *(constant)* | — | **Credit** (2:110) = `Harry S. Truman Library` | *Credit Line* | Credit |
| *(not mapped)* | — | **SpecialInstructions** (2:40) is left **blank** | *Instructions* | Special Instructions |
| *(constant)* | — | **CodedCharacterSet** = UTF-8 | (automatic) | (automatic) |

\* Column letters can move if the template changes. **Always confirm a column by its
row-4 label, not by its letter.**

> **Watch the Adobe labels.** In Adobe File Info, the box called **"Title"** is the
> IPTC **ObjectName**, so the **Accession Number** goes there. The spreadsheet's
> *Title* goes in **"Headline"**. Mixing these up is the most common manual error.

Notes:

- HPM trims leading and trailing spaces from the Accession Number. Do the same.
- HPM does not trim spaces from other fields, but it does remove invisible control
  characters (except line breaks and tabs).
- HPM always writes `Harry S. Truman Library` to **Credit**, whatever the spreadsheet
  says.
- HPM writes **IPTC-IIM** fields (the "legacy" IPTC block), not XMP. Some GUI tools
  write XMP, IIM, or both. See [Step 5](#step-5--metadata-embedding).

---

## 6. Reference: Date Rules

HPM builds **DateCreated** in the form `YYYY-MM-DD`. When part of the date is unknown,
that part is written as zeros.

1. **Production date first.** HPM uses the *Month*, *Day*, and *Year* columns (row-1
   names `productionDateMonth`, `productionDateDay`, `productionDateYear`).
2. **Fallback:** If all three production cells are blank (or invalid), HPM uses the
   *Start Month / Start Day / Start Year (Date Range)* columns.
3. **Placeholder:** If neither date has usable data, HPM writes `0000-00-00`.

| Month | Day | Year | DateCreated | Type |
|------:|----:|-----:|-------------|------|
| 3 | 4 | 1947 | `1947-03-04` | full |
| 3 | *(blank)* | 1947 | `1947-03-00` | partial |
| *(blank)* | *(blank)* | 1947 | `1947-00-00` | partial |
| *(blank)* | *(blank)* | *(blank)* | try date range, else `0000-00-00` | placeholder |

A date is **invalid**, and the next source is tried, if:

- any cell holds non-numeric text (for example, `ca. 1947`), or
- the month is not 1–12, or
- the day is not 1–31.

Excel often stores numbers like `1947` as `1947.0`. Treat that as `1947`.

**Record every partial and placeholder date in the batch log.** HPM reports these so
an archivist or photo processor can review them.

---

## 7. Set Up the Batch Folder

HPM creates the folder structure below for every batch. Create the same structure by
hand so that the file locations match HPM batches.

```
<BatchName>\
├── input\
│   ├── spreadsheet\
│   └── tiff\
├── output\
│   ├── csv\
│   ├── tiff_processed\
│   ├── jpeg\
│   ├── jpeg_resized\
│   └── jpeg_watermarked\
├── reports\
├── logs\
└── delivery\
```

**GUI:** In File Explorer, create each folder with **New ▸ Folder**.

**CLI (PowerShell):**

```powershell
$Batch = "D:\HPM_Batches\2026-11_Lindsay"     # <-- change to your batch folder
"input\spreadsheet","input\tiff","output\csv","output\tiff_processed","output\jpeg",
"output\jpeg_resized","output\jpeg_watermarked","reports","logs","delivery" |
  ForEach-Object { New-Item -ItemType Directory -Force (Join-Path $Batch $_) | Out-Null }
Set-Location $Batch
```

The PowerShell snippets in the rest of this document assume:

- you are in the batch folder (`Set-Location $Batch`), and
- these variables point to the tools:

```powershell
$ExifTool  = "C:\Tools\exiftool.exe"          # <-- path to exiftool.exe
$Magick    = "C:\Tools\ImageMagick\magick.exe" # <-- path to magick.exe
$Watermark = "C:\Tools\Copyright_Watermark.png"
```

Start a batch log now. Use [Appendix A](#appendix-a--batch-log-template). It takes the
place of HPM's `logs\`, `reports\`, and step-status tracking.

### Date and time stamps

Use the same date/time formats as HPM, so that manual records sort and read like HPM
records.

| Where | Format | Example |
|-------|--------|---------|
| Dates and times written in logs, reports, and this document | `YYYY-MM-DD HHMM TZ` (24-hour clock, time-zone initials) | `2026-11-29 1016 CST` |
| Report file names | `REPORT_<NAME>-YYYY-MM-DD_HH-MM-SS.txt` | `REPORT_METADATA_EMBEDDING-2026-11-29_10-16-00.txt` |

Use `CST` from November to March and `CDT` from March to November. HPM shows its own
version stamp the same way, in the main window: `v1.9.x | YYYY-MM-DD HHMM CST`.

To get a stamp in PowerShell:

```powershell
Get-Date -Format "yyyy-MM-dd HHmm"      # add CST or CDT after it
Get-Date -Format "yyyy-MM-dd_HH-mm-ss"  # for report file names
```

---

## Step 1 — Excel Spreadsheet Preparation

### What HPM does

1. You choose an `.xlsx` or `.xls` file.
2. HPM checks that one of the first rows (in the current template, row 4) has
   **`HST - DRUPAL FIELDS`** in column A.
3. HPM checks that the same row contains all seven mapping labels: `Title`,
   `Accession Number`, `Restrictions`, `Scopenote`, `Related Collection`,
   `Source Photographer`, `Institutional Creator`.
4. HPM checks that at least one data row follows the mapping row.
5. HPM copies the file into `input\spreadsheet\`. If a file with the same name is
   already there, the copy gets a suffix: `_1`, `_2`, and so on. The original file is
   never changed.

### Manual procedure (GUI and CLI are the same)

1. Copy the cataloging spreadsheet into `input\spreadsheet\`. **Work on this copy only.**
2. Open the copy in Excel and check:
   - [ ] Column A of the mapping row (row 4) reads `HST - DRUPAL FIELDS…`.
   - [ ] All seven mapping labels appear in that row, spelled exactly as listed above.
   - [ ] Row 5 holds IPTC hints (`Headline`, `ObjectName`, …). **This is not data.**
         HPM skips it.
   - [ ] Photo data starts on **row 6**.
   - [ ] Every row that should be processed has an **Accession Number**.
   - [ ] No Accession Number appears twice.
3. Write the spreadsheet file name, the number of data rows, and any problems in the
   batch log.

---

## Step 2 — CSV Conversion

### What HPM does

HPM reads the spreadsheet, renames the seven mapped columns to their IPTC names (see
[Section 5](#5-reference-field-mapping)), builds **DateCreated** using the
[date rules](#6-reference-date-rules), and writes `output\csv\export.csv` as **UTF-8**.
HPM also lists every partial or placeholder date found.

### Manual procedure — build an "Embed" sheet in Excel (both paths)

In the working copy of the spreadsheet, add a worksheet named **`Embed`**. Put the
headers below in row 1. Then enter the formulas in row 2. Each formula reads from
spreadsheet row 6, the first data row.

In the formulas, replace `Data` with the name of the worksheet that holds the catalog
data. If that name contains spaces, wrap it in quotes, like `'Photo Data'!AJ6`. Check
every column letter against its row-4 label before you start.

| Col | Header (row 1) | Formula (row 2) |
|-----|----------------|-----------------|
| A | `SourceFile` | `="output/tiff_processed/"&TRIM(Data!AJ6)&".tif"` |
| B | `ObjectName` | `=TRIM(Data!AJ6)` |
| C | `Headline` | `=""&Data!F6` |
| D | `Caption-Abstract` | `=""&Data!AM6` |
| E | `Source` | `=""&Data!AU6` |
| F | `By-line` | `=""&Data!AN6` |
| G | `By-lineTitle` | `=""&Data!AO6` |
| H | `CopyrightNotice` | `=""&Data!T6` |
| I | `DateCreated` | *(see below)* |
| J | `Credit` | `Harry S. Truman Library` |

`=""&cell` keeps an empty cell empty. Without it, Excel shows a `0`.

**DateCreated formula (column I).** This formula uses production date columns X/Y/Z
and falls back to the date-range columns AB/AC/AD:

```
=IFERROR(IF(COUNTA(Data!X6:Z6)>0,
   TEXT(--("0"&Data!Z6),"0000")&"-"&TEXT(--("0"&Data!X6),"00")&"-"&TEXT(--("0"&Data!Y6),"00"),
   NA()),
 IFERROR(IF(COUNTA(Data!AB6:AD6)>0,
   TEXT(--("0"&Data!AD6),"0000")&"-"&TEXT(--("0"&Data!AB6),"00")&"-"&TEXT(--("0"&Data!AC6),"00"),
   NA()),
 "0000-00-00"))
```

Then:

1. Fill all formulas down so there is one `Embed` row per data row.
2. Check column I by eye. A month above `12` or a day above `31` is invalid. Fix it in
   the source cells, or replace it with the fallback.
3. **Delete every `Embed` row where `ObjectName` is blank.** HPM skips these rows.
4. Select the `Embed` sheet ▸ **Copy** ▸ open a **new workbook** ▸ **Paste Special ▸
   Values**.
5. In the new workbook, choose **File ▸ Save As ▸ "CSV UTF-8 (Comma delimited)
   (\*.csv)"**. Name the file `output\csv\embed.csv`.

> ⚠️ Choose **CSV UTF-8**, not plain **"CSV (Comma delimited)"**. Plain CSV saves in
> the Windows-1252 code page. That corrupts accented characters, such as the ñ and é
> in *Niños Héroes*. This one choice prevents most encoding problems.

6. In the batch log, list every `DateCreated` ending in `-00` (partial) and every
   `0000-00-00` (placeholder), with its Accession Number.

> HPM names this file `export.csv` and uses slightly different columns. This procedure
> uses `embed.csv` instead, with a `SourceFile` column and a `Credit` column. That
> format lets ExifTool read the file directly in Step 5.

---

## Step 3 — Unicode Filtering (Mojibake Repair)

### What HPM does

HPM scans the text fields (`Headline`, `Caption-Abstract`, `Source`, `By-line`,
`By-lineTitle`, `CopyrightNotice`) for **mojibake**. Mojibake is garbled text produced
when UTF-8 text is read with the wrong encoding. For example, `NiÃ±os` should be
`Niños`. HPM suggests a fix for each problem. You accept the fix, edit it, or skip it.
HPM then saves the corrected CSV and writes a report.

### Common mojibake patterns

| You see | Should be | You see | Should be |
|---------|-----------|---------|-----------|
| `Ã±` | ñ | `â€™` | ' (apostrophe) |
| `Ã©` | é | `â€œ` / `â€\u009d` | " " |
| `Ã¡` / `Ã³` / `Ãº` / `Ã­` | á / ó / ú / í | `â€“` / `â€”` | – / — |
| `Ã¼` / `Ã¶` / `Ã¤` | ü / ö / ä | `â€¦` | … |
| stray `Â` | (delete) | `�` | **unrecoverable**: retype from the source record |

The `�` character (the "replacement character") means the original letter was lost
before the file reached you. No tool can recover it. Look up the correct spelling and
type it in.

### Path A — PowerShell scan

```powershell
Select-String -Path .\output\csv\embed.csv -Encoding UTF8 -Pattern 'Ã|Â|â€|�' |
  Select-Object LineNumber, Line |
  Tee-Object -FilePath .\reports\step3_mojibake_scan.txt
```

Fix each line it reports. Make the fix in the **spreadsheet**, then rebuild
`embed.csv` (Step 2, items 4–5). The source and the CSV then stay in agreement. If no
lines are reported, the CSV is clean.

### Path B — Excel scan

1. Open the `Embed` sheet. Press **Ctrl+F ▸ Options ▸ Within: Workbook**.
2. Search in turn for `Ã`, `Â`, `â€`, and `�`. Use **Find All** to list every hit.
3. Correct each hit in the source data, using the table above.
4. Save `embed.csv` again as **CSV UTF-8**.

### Verify

Open `embed.csv` in **Notepad**. The status bar should read **UTF-8** (or
**UTF-8 with BOM**). Accented names should display correctly.

Record each fix in the batch log: row, field, original text, and corrected text.

---

## Step 4 — TIFF Bit-Depth Conversion

### What HPM does

1. **Copy Raw Tiffs:** You choose the folder of raw scans. HPM copies them into
   `input\tiff\`.
2. HPM reads **BitsPerSample** from each TIFF. A file is 16-bit if the value contains
   `16` and does not contain `8`.
3. HPM converts each 16-bit TIFF to 8-bit by dividing each pixel value by 256. It
   **overwrites the file in `input\tiff\`**, keeps the DPI, and saves with Adobe
   Deflate (ZIP) compression. 8-bit files are left alone.

Your original scans in their source folder are never changed. Only the copies in
`input\tiff\` are converted.

### Prep (both paths)

1. Copy all raw TIFFs into `input\tiff\`. **Copy them. Do not move them.**
2. Check that each file name (without `.tif`) matches an Accession Number exactly.
   Case, hyphens, and spaces all count.
3. Keep back sides of prints named `<Accession>_verso.tif` (or `_Verso`). These are
   carried through without metadata; see Step 5.

### Path A — ExifTool + ImageMagick

```powershell
# 1. List the 16-bit TIFFs and save the list as the report
$sixteen = & $ExifTool -q -ext tif -ext tiff `
    -if '$BitsPerSample =~ /16/ and $BitsPerSample !~ /8/' `
    -p '$Directory/$FileName' input/tiff
$sixteen | Set-Content .\reports\step4_16bit_list.txt
"16-bit TIFFs found: $($sixteen.Count)"

# 2. Convert each one to 8-bit in place (keeps DPI, ZIP/Deflate compression)
foreach ($f in $sixteen) { & $Magick mogrify -depth 8 -compress Zip $f }

# 3. Verify: this should print nothing
& $ExifTool -q -ext tif -ext tiff -if '$BitsPerSample =~ /16/' -p '$FileName' input/tiff
```

### Path B — GUI

**Find 16-bit files (File Explorer):**

1. Open `input\tiff\` in **Details** view.
2. Right-click a column header ▸ **More…** ▸ tick **Bit depth**.
3. Read the Bit depth column:
   - **48** = 16-bit color and **16** = 16-bit grayscale. These need conversion.
   - **24** = 8-bit color and **8** = 8-bit grayscale. These are already correct.

**Convert (Adobe Photoshop):**

1. Open the file. Choose **Image ▸ Mode ▸ 8 Bits/Channel**.
2. Choose **File ▸ Save** (not Save As). In **TIFF Options**, set
   **Image Compression: ZIP**.
3. For many files, record these steps as an **Action**. Then run it with
   **File ▸ Automate ▸ Batch** on the 16-bit files.

**Convert (GIMP, free):**

1. Choose **Image ▸ Precision ▸ 8 bit integer**.
2. Choose **File ▸ Overwrite *filename*.tif**. Compression: **Deflate**.

**Verify:** Every file in `input\tiff\` now shows a Bit depth of 24 or 8. Check the
dimensions and DPI of one converted file: **Properties ▸ Details ▸ Horizontal
resolution**. They must match the original.

---

## Step 5 — Metadata Embedding

This is the core step. Everything after it carries this metadata forward.

### What HPM does

1. HPM compares the CSV with `input\tiff\`. It counts:
   - CSV records that have an Accession Number,
   - TIFF files,
   - matches, and
   - records with no TIFF.

   It can also write a comparison report.
2. For each CSV record whose `<Accession>.tif` (or `.tiff`) exists, HPM:
   - **copies** the TIFF to `output\tiff_processed\`, and
   - writes all fields into the copy **in one ExifTool command**:
     ```
     exiftool -overwrite_original_in_place -IPTC:CodedCharacterSet=UTF8
              -Headline=… -Credit="Harry S. Truman Library" -By-line=…
              -SpecialInstructions= -ObjectName=… -Source=… -Caption-Abstract=…
              -DateCreated=YYYY-MM-DD -CopyrightNotice=… -By-lineTitle=…
              output\tiff_processed\<Accession>.tif
     ```
     `-overwrite_original_in_place` updates only the metadata. Pixel data and bit
     depth are not touched.
3. HPM lists records that have no TIFF, or whose TIFF was locked by another program,
   as **missing**.
4. After embedding, HPM copies every `*_verso.tif` file to `output\tiff_processed\`
   **without** adding metadata.

### Path A — ExifTool reads the CSV directly

```powershell
# 1. Copy matching TIFFs to tiff_processed and list missing ones
$rows = Import-Csv .\output\csv\embed.csv -Encoding UTF8
$missing = @()
foreach ($r in $rows) {
    $id  = $r.ObjectName.Trim()
    $src = @("input\tiff\$id.tif", "input\tiff\$id.tiff") | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($src) { Copy-Item $src "output\tiff_processed\$id.tif" -Force }
    else      { $missing += $id }
}
"Records: $($rows.Count)   Missing TIFFs: $($missing.Count)"
$missing | Set-Content .\reports\step5_missing_tiffs.txt

# 2. TIFFs with no CSV record (a typo in a file name or an Accession Number?)
$ids = $rows.ObjectName | ForEach-Object { $_.Trim() }
Get-ChildItem input\tiff\* -Include *.tif,*.tiff |
  Where-Object { $_.BaseName -notin $ids -and $_.BaseName -notmatch '_verso$' } |
  Select-Object -ExpandProperty Name | Set-Content .\reports\step5_tiff_without_record.txt

# 3. Embed: ExifTool matches each CSV row to a file by the SourceFile column
& $ExifTool -csv=output/csv/embed.csv -IPTC:CodedCharacterSet=UTF8 `
    -overwrite_original_in_place -ext tif output/tiff_processed

# 4. Copy verso images (no metadata), as HPM does
Get-ChildItem input\tiff\* -Include *_verso.tif,*_verso.tiff |
  Copy-Item -Destination output\tiff_processed\

# 5. Verify: one tab-separated row per file
& $ExifTool -T -FileName -ObjectName -Headline -DateCreated -CopyrightNotice -Credit -BitsPerSample `
    output/tiff_processed | Set-Content -Encoding UTF8 .\reports\step5_verify.txt
```

Review both reports before you continue. Each missing TIFF needs a decision: find the
scan, fix the file name, or note it as out of scope in the batch log.

Notes:

- Step 1 of the script renames any `.tiff` file to `.tif` as it copies. That keeps the
  `SourceFile` column simple. HPM keeps the original extension.
- ExifTool reads the CSV as UTF-8. Passing the values through a CSV, rather than typing
  them on the command line, avoids Windows code-page problems with accented
  characters.
- ExifTool skips empty CSV cells; it does not write them. This gives the same result
  as HPM writing an empty value.

### Path B — Enter metadata by hand

First, copy the files:

1. Copy each TIFF that has a record from `input\tiff\` to `output\tiff_processed\`.
2. List any records with no TIFF in the batch log. Sorting both lists in Excel side by
   side makes this quick.

Then embed with **one** of the tools below. Keep the `Embed` sheet open next to it, so
you can copy and paste each value instead of retyping it.

**Option 1 — XnView MP (recommended for GUI; writes IPTC-IIM like HPM)**

1. Open `output\tiff_processed\` in XnView MP. Select one image.
2. Choose **Tools ▸ Metadata ▸ Edit IPTC/XMP…** and use the **IPTC** tab.
3. Fill in each field from that image's `Embed` row, using the
   [mapping table](#5-reference-field-mapping): Object Name, Headline, Caption,
   Source, By-line, By-line Title, Copyright Notice, Date Created, and
   Credit = `Harry S. Truman Library`.
4. Choose UTF-8 encoding if the dialog offers a choice. Then **Write**.
5. Constant fields such as **Credit** can be set for all files at once:
   select them all, then **Edit IPTC/XMP**, and fill in only Credit.

**Option 2 — Adobe Bridge**

1. Open `output\tiff_processed\` in Bridge.
2. **Credit for all files at once:** Create a metadata template with
   **Credit Line = Harry S. Truman Library**
   (**Tools ▸ Create Metadata Template**). Select all files and apply it with
   **Tools ▸ Append Metadata**.
3. **Per-image fields:** Select one image. Choose **File ▸ File Info ▸ IPTC**, then
   fill in:
   - **Title** = Accession Number. ⚠️ This is the IPTC ObjectName; see the note in
     Section 5.
   - **Headline** = spreadsheet *Title*
   - **Description** = Scopenote
   - **Creator** = Source Photographer
   - **Creator: Job Title** = Institutional Creator
   - **Source** = Related Collection
   - **Copyright Notice** = Restrictions
   - **Date Created** = DateCreated
4. Click **OK**. Repeat for each image.

> **IIM vs. XMP caution:** Bridge and Photoshop store IPTC mainly as **XMP**. HPM
> writes **IPTC-IIM**. If downstream systems (NARA catalog ingest, Drupal) read IIM,
> check that the IIM block was written, using the verify step below or XnView MP's
> IPTC tab. If it was not, use XnView MP or Path A for embedding.

> **Partial dates in GUI tools:** Some GUI date pickers do not accept `00` for an
> unknown month or day. If a tool refuses `1947-00-00`, record that in the batch log
> and use Path A or XnView MP for those images.

### Verify (both paths)

For each of 3–5 images chosen at random, plus every image with an accented name:

- **ExifTool** (if available):
  `exiftool -G1 -IPTC:all output\tiff_processed\<Accession>.tif`
- **GUI:** Look at XnView MP's **Info ▸ IPTC** panel, or Bridge's **Metadata** panel.

Then check:

- [ ] All eight per-image fields match the spreadsheet row, and Credit is correct.
- [ ] Accented characters display correctly.
- [ ] The image still opens. Its bit depth and dimensions are unchanged.

---

## Step 6 — JPEG Conversion

### What HPM does

For **every** TIFF in `output\tiff_processed\`, versos included, HPM:

- converts the image to RGB, placing any transparency on a white background,
- saves `<name>.jpg` at **quality 85** (adjustable) in `output\jpeg\`, and then
- copies **all** metadata from the TIFF to the JPEG:
  `exiftool -TagsFromFile <tif> -all:all -overwrite_original <jpg>`

### Path A — ImageMagick + ExifTool

```powershell
Get-ChildItem output\tiff_processed\* -Include *.tif,*.tiff | ForEach-Object {
    $jpg = "output\jpeg\$($_.BaseName).jpg"
    & $Magick "$($_.FullName)[0]" -background white -alpha remove -alpha off `
        -type TrueColor -quality 85 $jpg
    & $ExifTool -q -TagsFromFile $_.FullName -all:all -overwrite_original $jpg
}
(Get-ChildItem output\jpeg\*.jpg).Count   # should equal the number of TIFFs
```

`[0]` tells ImageMagick to read only the main image. Some TIFFs also hold a small
thumbnail.

### Path B — GUI

**Adobe Photoshop (keeps metadata automatically):**

1. Choose **File ▸ Scripts ▸ Image Processor**.
2. **Source:** `output\tiff_processed\`.
3. **Save in a location:** `output\jpeg\`. (Image Processor adds a `JPEG` subfolder;
   move the files up a level afterwards.)
4. Tick **Save as JPEG**, with **Quality 10** (about the same as 85%).
   Leave **Resize to Fit** unticked.
5. Click **Run**.

**XnView MP:**

1. Select all TIFFs. Choose **Tools ▸ Batch Convert**.
2. **Output:** JPEG, quality 85. Folder: `output\jpeg\`.
3. Under the JPEG settings, tick **Keep metadata** (EXIF/IPTC/XMP).

**IrfanView:** **File ▸ Batch Conversion** ▸ Output format JPG ▸ **Options** ▸
Quality 85 and tick **Keep original EXIF/IPTC/XMP data**. Some IrfanView versions do
not carry IPTC over from TIFF, so check the result.

**Verify:** Open 2–3 JPEGs and confirm that the IPTC fields from Step 5 are present.
If they are missing, copy them over with ExifTool (Path A, second command inside the
loop). If ExifTool is unavailable, use Photoshop Image Processor.

---

## Step 7 — JPEG Resizing

### What HPM does

HPM fits each JPEG inside an **800 × 800** box, keeping the aspect ratio. The longer
side becomes 800 px. It uses Lanczos resampling and saves at **quality 85**.

- Images already within 800 × 800 are re-saved without resizing.
  **Images are never enlarged.**
- After saving, HPM copies all metadata again with `-TagsFromFile … -all:all`.
- Output goes to `output\jpeg_resized\`, with the same file names.

### Path A — ImageMagick + ExifTool

```powershell
Get-ChildItem output\jpeg\*.jpg | ForEach-Object {
    $out = "output\jpeg_resized\$($_.Name)"
    & $Magick $_.FullName -filter Lanczos -resize "800x800>" -quality 85 $out
    & $ExifTool -q -TagsFromFile $_.FullName -all:all -overwrite_original $out
}
```

In `800x800>`, the `>` means "shrink only, never enlarge".

### Path B — GUI

- **Photoshop Image Processor:** Same settings as Step 6, but with these changes:
  - Source: `output\jpeg\`. Destination: `output\jpeg_resized\`.
  - Tick **Resize to Fit**, with W = **800** and H = **800**.

  Steps 6 and 7 can also be done in a single Image Processor run from
  `tiff_processed`, provided you still keep a copy in `output\jpeg\` for the record.
- **IrfanView Batch Conversion ▸ Use advanced options ▸ Advanced:**
  - **Resize:** Set long side to **800** pixels.
  - Tick **Preserve aspect ratio**, **Use resample function**, and
    **Don't enlarge smaller images**.
  - Quality 85, and keep EXIF/IPTC/XMP.
- **XnView MP Batch Convert ▸ Actions ▸ Image ▸ Resize:**
  - Fit inside 800 × 800 with **Keep ratio** on.
  - Set Enlarge/Reduce to **Reduce only**.
  - Keep metadata.

**Verify:** The longer side of every file is 800 px or less. Use **Explorer ▸ Details
▸ Dimensions**. The IPTC fields are still present.

---

## Step 8 — Watermarking

### What HPM does

1. HPM reads **IPTC:CopyrightNotice** from each JPEG in `output\jpeg_resized\`.
2. An image is **restricted** if that field contains the word `restricted` (in any
   capitalization) and does not contain `unrestricted`. Values such as
   `Undetermined`, `Unrestricted`, or a blank field are **not** watermarked.
3. **Restricted images:**
   - HPM scales `Copyright_Watermark.png` so its longer side equals the image's longer
     side, then anchors it at the top-left corner and crops it to the image size.
   - It sets the watermark's opacity to **30 %** (adjustable), places it over the
     image, and saves at **quality 95**.
   - It copies all metadata back with `-TagsFromFile`.
4. **Unrestricted images:** HPM re-saves them at quality 95 with their metadata.
5. All output goes to `output\jpeg_watermarked\`.

### Path A — ExifTool + ImageMagick

```powershell
# 1. List the restricted images
$restricted = & $ExifTool -q -ext jpg `
    -if '$IPTC:CopyrightNotice =~ /restricted/i and $IPTC:CopyrightNotice !~ /unrestricted/i' `
    -p '$FileName' output/jpeg_resized
$restricted | Set-Content .\reports\step8_restricted_list.txt
"Restricted: $($restricted.Count)"

# 2. Watermark restricted images; copy the rest unchanged
Get-ChildItem output\jpeg_resized\*.jpg | ForEach-Object {
    $out = "output\jpeg_watermarked\$($_.Name)"
    if ($restricted -contains $_.Name) {
        $w, $h = (& $Magick identify -format "%w %h" $_.FullName) -split ' '
        $long  = [Math]::Max([int]$w, [int]$h)
        & $Magick $_.FullName `
            '(' $Watermark -resize "${long}x${long}" -background none -gravity NorthWest `
                -extent "${w}x${h}" -channel A -evaluate multiply 0.30 +channel ')' `
            -gravity NorthWest -compose over -composite -quality 95 $out
        & $ExifTool -q -TagsFromFile $_.FullName -all:all -overwrite_original $out
    } else {
        Copy-Item $_.FullName $out
    }
}
```

In PowerShell, the `'('` and `')'` must be quoted exactly as shown.

Unrestricted images are **copied** instead of re-saved. This avoids a second round of
JPEG compression. Their metadata is identical, but their file sizes will differ
slightly from HPM output.

### Path B — GUI

1. **Find the restricted images:** Filter the `Embed` sheet's **CopyrightNotice**
   column for "restricted", leaving out "unrestricted". Write the list of Accession
   Numbers in the batch log.
2. **Copy** every file from `output\jpeg_resized\` to `output\jpeg_watermarked\`.
3. **Watermark each restricted copy (Photoshop):**
   1. Open the copy. Choose **File ▸ Place Embedded…** and pick
      `Copyright_Watermark.png`.
   2. Scale the watermark so its longer side matches the image's longer side.
      Align it to the top-left corner and press **Enter**.
   3. In the Layers panel, set the watermark layer's **Opacity to 30 %**.
   4. Choose **File ▸ Save As ▸ JPEG**, quality **11–12** (about 95), and replace the
      copy. Photoshop keeps the IPTC metadata.

   For many images, record steps 1–4 as an Action and run **File ▸ Automate ▸ Batch**
   on the restricted files only.
4. **IrfanView alternative:**
   - Choose **Batch Conversion ▸ Advanced ▸ Add watermark image**.
   - Pick `Copyright_Watermark.png`, set position **Top-left**, and set transparency
     to match 30 % opacity.
   - Run it **only on the restricted files**, with quality 95 and keep IPTC.

**Verify:**

- [ ] Every restricted image shows the watermark, and no unrestricted image does.
- [ ] The file count in `jpeg_watermarked` equals the count in `jpeg_resized`.
- [ ] Watermarked images still carry their IPTC fields.

---

## Final Delivery Package

### What HPM does

1. HPM copies `output\tiff_processed\*` to `delivery\tiff_delivery\`.
2. It copies `output\jpeg_watermarked\*` to `delivery\jpeg_delivery\`.
3. It moves the intermediate files `output\jpeg\` and `output\jpeg_resized\` to
   `trash\jpeg_converted\` and `trash\jpeg_resized\`.
4. Emptying the trash is a separate step, done later.

### Path A

```powershell
New-Item -ItemType Directory -Force delivery\tiff_delivery, delivery\jpeg_delivery,
    trash\jpeg_converted, trash\jpeg_resized | Out-Null
Copy-Item output\tiff_processed\*   delivery\tiff_delivery\
Copy-Item output\jpeg_watermarked\* delivery\jpeg_delivery\
Move-Item output\jpeg\*         trash\jpeg_converted\
Move-Item output\jpeg_resized\* trash\jpeg_resized\
```

### Path B

Do the same copies and moves in File Explorer. Delete `trash\` only after the delivery
has been accepted.

---

## Quality Control Checklist

Complete this checklist for every batch processed without HPM.

- [ ] **Counts agree:** records with an Accession Number = TIFFs in `tiff_processed`
      (not counting versos) = JPEGs in `jpeg_delivery` (not counting versos). Every
      difference is explained in the batch log.
- [ ] **Spot check:** At least 5 images, or 10 %, whichever is more, checked
      field by field against the spreadsheet. Always include every image with
      accented characters, partial dates, or restrictions.
- [ ] **Encoding:** No `Ã`, `â€`, `Â`, or `�` in any embedded field.
- [ ] **Bit depth:** All delivered TIFFs are 8-bit (Bit depth 24 or 8).
- [ ] **JPEG size:** Longest side ≤ 800 px.
- [ ] **Watermarks:** Present on all restricted images and on no others.
- [ ] **Credit:** `Harry S. Truman Library` on every image except versos.
- [ ] **Batch log:** Complete, and saved in `logs\`.

**Comparing with HPM output (practice runs).** When HPM is available, process the
same test batch both ways. Then compare the metadata:

```powershell
& $ExifTool -csv -IPTC:all <HPM_batch>\output\tiff_processed    > hpm.csv
& $ExifTool -csv -IPTC:all <manual_batch>\output\tiff_processed > manual.csv
Compare-Object (Get-Content hpm.csv) (Get-Content manual.csv)
```

The only expected difference is in `SourceFile` paths.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Accented letters show as `Ã©` or `Ã±` | CSV was saved as plain "CSV", not "CSV UTF-8" | Save as **CSV UTF-8** again (Step 2) |
| `�` in a field | Character was lost in the source spreadsheet | Retype it from the paper or catalog record |
| ExifTool: `No SourceFile` or "not found in CSV" warnings | `SourceFile` paths don't match, or ExifTool wasn't run from the batch folder | Run from the batch folder. Use forward slashes `output/tiff_processed/…` in both the CSV and the command. |
| First CSV column not recognized | Byte-order mark (BOM) at the start of the file | Open in Notepad ▸ **Save As** ▸ Encoding **UTF-8** (not "with BOM") |
| "File is locked" or "being used by another process" | Image is open in a viewer or in Bridge preview | Close all viewers and retry that file |
| Record reported missing, but the TIFF exists | Name mismatch (extra space, `–` en dash vs `-` hyphen, letter case) | Make the file name match the Accession Number exactly |
| JPEG has no IPTC after conversion | The GUI tool dropped the metadata | Run `exiftool -TagsFromFile <tif> -all:all -overwrite_original <jpg>`, or use Photoshop Image Processor |
| Watermark missing on a restricted image | CopyrightNotice is not literally "Restricted…" | Check the spelling in the spreadsheet. The test is a text search for "restricted". |
| ImageMagick in PowerShell: `Missing expression after '('` | Parentheses not quoted | Use `'('` and `')'` |
| `magick` is blocked by security policy | Executable not approved | Use Path B for Steps 4, 6–8 |
| `exiftool` is blocked | Executable not approved | Use XnView MP for Step 5. Use Photoshop Image Processor (which keeps metadata) for Steps 6–8. |

---

## Appendix A — Batch Log Template

Copy this into `logs\BATCH_LOG_<BatchName>.md` (or a Word or Excel file) and fill it in
as you go.

```
HPM CONTINGENCY BATCH LOG
=========================
Batch name:            ______________________
Spreadsheet file:      ______________________
Processed by:          ______________________     Dates: __________ to __________
Reason HPM not used:   ______________________
Path used (A/B/mixed): ______________________
Tool versions:         ExifTool ____  ImageMagick ____  Other ____________

STEP  DONE  DATE   BY    COUNTS / NOTES
 1    [ ]   ____   ____  Data rows: ____  Problems: ______________________
 2    [ ]   ____   ____  Embed rows: ____  Partial dates: ____  Placeholders: ____
 3    [ ]   ____   ____  Mojibake fixes: ____  (list below)
 4    [ ]   ____   ____  TIFFs: ____  16-bit converted: ____
 5    [ ]   ____   ____  Embedded: ____  Missing TIFFs: ____  TIFFs w/o record: ____  Versos: ____
 6    [ ]   ____   ____  JPEGs created: ____
 7    [ ]   ____   ____  Resized: ____  Already small: ____
 8    [ ]   ____   ____  Restricted/watermarked: ____  Unrestricted: ____
 Del  [ ]   ____   ____  tiff_delivery: ____  jpeg_delivery: ____
 QC   [ ]   ____   ____  Spot-checked: ____ images   Checked by: ________

PARTIAL / PLACEHOLDER DATES
  Accession        DateCreated    Source (production / range / none)
  ______________   ____________   __________________

MOJIBAKE FIXES
  Row   Accession     Field            Original  ->  Corrected
  ___   ___________   ______________   _________     _________

MISSING / UNMATCHED FILES AND DECISIONS
  ____________________________________________________________
```
