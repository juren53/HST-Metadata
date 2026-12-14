# HPM Glossary

Updated: 2026-12-13 1846 CST

The terms HPM (HSTL Photo Metadata Framework) uses, with the meaning each has **in this project**. Some are archival or photo-metadata terms (IPTC field names in `code` style), some come from HPM's own code, folders and menus. For the full column-to-field table, see [DATA_DICTIONARY.md](DATA_DICTIONARY.md). For step-by-step use, see [USER_GUIDE.md](USER_GUIDE.md).

Terms are grouped by topic and sorted alphabetically within each group. *See also* points to related entries. Folder paths are relative to the batch folder unless they start with `~` (your Windows home folder).

## The archive and its records

**Accession number**: the unique identifier HSTL gives each photo. It is the spreadsheet's `Accession Number` column, becomes the IPTC `ObjectName`, and must match the TIFF's file name (`<accession number>.tif`). Step 5 finds each photo's TIFF by it. *See also* `ObjectName`, Missing image.

**Credit line**: who the photo is credited to. HPM always writes `Credit` = `Harry S. Truman Library` in Step 5, whatever the spreadsheet says. *See also* `Credit`.

**DateCreated**: when the photo was taken, as `YYYY-MM-DD`. Built in Step 2 from the spreadsheet's date columns. *See also* Partial date, Placeholder date, `productionDate`, `coverageStartDate`.

**Partial date**: a date with an unknown part written as `00`: `1947-00-00` (year only) or `1947-06-00` (year and month). HPM keeps partial dates and lists them in Step 2's non-standard date report. *See also* Placeholder date.

**Placeholder date**: `0000-00-00`, written when a record has no usable date in any date column. Listed in Step 2's non-standard date report, with the reason. *See also* Partial date.

**Restricted**: a photo whose `CopyrightNotice` contains the word "restricted" (any capitals) but not "unrestricted". Restricted photos get the copyright watermark in Step 8; all others are copied unchanged. *See also* Watermark, `CopyrightNotice`.

**Scope note** (`Scopenote`): the archivist's description of what the photo shows. Becomes the IPTC `Caption-Abstract`.

**Verso**: the back of a photo print, scanned as its own TIFF and named `<accession number>_verso.tif` (or `_Verso`). Versos have no spreadsheet row. Step 5 copies them to `output/tiff_processed/` without embedding metadata, so they travel with the front.

## Metadata standards and fields

**`By-line`**: IPTC field for the photographer. From the spreadsheet's `Source Photographer` column.

**`By-lineTitle`**: IPTC field for the photographer's title or organization. From `Institutional Creator`.

**`Caption-Abstract`**: IPTC field for the description. From `Scopenote`.

**`CodedCharacterSet`**: IPTC setting for how the text in the other fields is encoded. Step 5 sets it to UTF-8, so accented letters and symbols display correctly in other programs. *See also* UTF-8, Mojibake.

**`CopyrightNotice`**: IPTC field for rights and restrictions. From `Restrictions`. Also decides Step 8's watermark. *See also* Restricted.

**`Credit`**: IPTC credit-line field. Always `Harry S. Truman Library`. *See also* Credit line.

**EXIF**: the camera and image-technical metadata inside an image file: size, resolution, bit depth (`BitsPerSample`). HPM reads EXIF (Step 4 checks bit depth) but writes only IPTC. *See also* IPTC.

**`Headline`**: IPTC field for the photo's title. From the spreadsheet's `Title` column.

**IPTC**: the International Press Telecommunications Council's photo-metadata standard (the "IIM" fields). The descriptive metadata HPM embeds in every TIFF in Step 5 are IPTC fields, so any photo program can read them. HPM writes 10: `Headline`, `Credit`, `By-line`, `SpecialInstructions`, `ObjectName`, `Source`, `Caption-Abstract`, `DateCreated`, `CopyrightNotice`, `By-lineTitle`.

**Metadata**: information about a photo stored inside the image file, rather than in a separate catalog: title, description, photographer, date, rights. *See also* IPTC, EXIF, Embedding.

**`ObjectName`**: IPTC field holding the accession number. *See also* Accession number.

**`Source`**: IPTC field for the collection the photo belongs to. From `Related Collection`.

**`SpecialInstructions`**: IPTC field HPM writes from the CSV's `SpecialInstructions` column when there is one; usually empty.

## The spreadsheet and CSV

**`coverageStartDate`**: the spreadsheet's second set of date columns (`coverageStartDateMonth`, `…Day`, `…Year`). Used for `DateCreated` only when `productionDate` is empty or invalid.

**CSV**: a plain-text table, one record per line. Step 2 writes the spreadsheet's metadata to `output/csv/export.csv`, and Steps 3 and 5 read it.

**Excel spreadsheet**: the `.xlsx` workbook of metadata, one row per photo, that starts every batch. Step 1 copies it into `input/spreadsheet/`. (Early versions of HPM read a Google Sheet instead; that is gone.)

**`export.csv`**: the CSV Step 2 writes in `output/csv/`: one row per photo, with columns named after the IPTC fields plus `DateCreated`. Step 3 may correct it in place.

**`g2c.py`**: the converter behind Step 2 ("Google to CSV", from when the source was a Google Sheet). Reads the Excel spreadsheet, finds the mapping row, builds `DateCreated` and writes `export.csv`.

**Mapping row**: the spreadsheet row whose first cell contains `HST - DRUPAL FIELDS`. Its cells (`Title`, `Accession Number`, `Restrictions`, `Scopenote`, `Related Collection`, `Source Photographer`, `Institutional Creator`) tell `g2c.py` which column holds which field. HPM looks for it in rows 1–5, and every row after it is data. Step 1 rejects a spreadsheet without it.

**Non-standard date report**: Step 2's list of every partial and placeholder date, with row number, accession number and reason. Shown in the Step 2 window and written to the batch log.

**`productionDate`**: the spreadsheet's main date columns (`productionDateMonth`, `…Day`, `…Year`). The first choice for `DateCreated`.

## The eight steps

**Step 1, Excel spreadsheet preparation**: choose the batch's Excel spreadsheet. HPM checks it has a mapping row with the required labels and copies it to `input/spreadsheet/`.

**Step 2, CSV conversion**: `g2c.py` turns the spreadsheet into `output/csv/export.csv` and reports non-standard dates.

**Step 3, Unicode filtering**: scans six text fields of `export.csv` (`Headline`, `Caption-Abstract`, `Source`, `By-line`, `By-lineTitle`, `CopyrightNotice`) for mojibake, and shows each problem record with a suggested fix. You accept the suggestion, type your own, or skip. *See also* Mojibake, ftfy.

**Step 4, TIFF bit depth test and conversion**: finds 16-bit TIFFs in `input/tiff/` and converts them to 8-bit, **overwriting the originals**, keeping their DPI. 8-bit TIFFs are left alone. *See also* Bit depth.

**Step 5, metadata embedding**: for each row of `export.csv`, copies `input/tiff/<accession number>.tif` to `output/tiff_processed/` and writes the 10 IPTC fields into the copy with ExifTool. Also copies versos. Writes a report to `reports/`. *See also* Missing image, Artifact record.

**Step 6, JPEG conversion**: makes a JPEG from each processed TIFF in `output/jpeg/`, keeping the metadata. Default quality 85. Transparent areas become white.

**Step 7, JPEG resizing**: shrinks each JPEG to fit inside an 800 × 800 pixel box (the default), keeping its shape and metadata, into `output/jpeg_resized/`. Quality 85 by default.

**Step 8, watermarking**: puts the copyright watermark over every restricted JPEG and copies the rest unchanged, into `output/jpeg_watermarked/`. Default opacity 30 %. *See also* Restricted, Watermark.

**Artifact record**: a CSV row that is a leftover header or label rather than a photo, for example a row whose `ObjectName` is `Accession Number` or `Headline`. Step 5 skips it.

**Missing image**: a CSV row with no matching TIFF in `input/tiff/`, or a TIFF that could not be written (for example because it is open in another program). Step 5 counts and lists them; they get no output.

**Revert**: set a completed step back to pending so it can be run again. For every step except 3, HPM asks first and then also deletes that step's files (for example, reverting Step 2 empties `output/csv/`). **Reverting Step 4 deletes the TIFFs in `input/tiff/`**, and because Step 4 overwrote any 16-bit originals, those cannot be recovered from the batch; copy the scans in again before rerunning.

## Batches and folders

**Archive** (batch): set a batch's status to archived, without deleting anything. **Reactivate** sets it back to active. Both are on the Batch menu and the batch list's right-click menu.

**Batch**: one set of photos processed together, with its own folder, configuration, step status and log. Created with File > New Batch. Status is **active**, **completed** or **archived**.

**Batch Data Summary**: Tools > Batch Data Summary (Ctrl+D): the file count and size of every folder in the current batch.

**Batch folder**: where one batch's files live, by default `C:\Data\HSTL_Batches\<batch name>`. The default parent folder is set in Edit > Set Location of Data Files.

**Batch registry**: the list of every batch HPM knows, with its folder and status, in `~/.hstl_photo_framework/config/batch_registry.yaml`.

**Delivery package**: the finished products, made with Tools > Create Delivery Package after all 8 steps are done. It copies `output/tiff_processed/` to `delivery/tiff_delivery/` and `output/jpeg_watermarked/` to `delivery/jpeg_delivery/`, and moves the intermediate JPEGs (`output/jpeg/`, `output/jpeg_resized/`) to `trash/`.

**`input/`**: what comes in: `input/spreadsheet/` (the Excel spreadsheet) and `input/tiff/` (the scanned TIFFs, put there by you).

**Mark as Complete**: set a batch's status to completed (Batch menu, or right-click the batch).

**`output/`**: what the steps make: `csv/`, `tiff_processed/`, `jpeg/`, `jpeg_resized/`, `jpeg_watermarked/`.

**Project configuration**: a batch's settings and step status, in `config/project_config.yaml` inside the batch folder.

**`reports/`**: each step's report files, named with the date and time they were run, for example `REPORT_METADATA_EMBEDDING-2026-04-14_10-22-05.txt`.

**Trash** (`trash/`): where the delivery package moves intermediate JPEGs. Tools > Empty Trash deletes them for good.

**Validate Project**: Tools > Validate Project (Ctrl+V): checks the current batch and reports whether it found issues.

## Image formats and processing

**Bit depth**: how many bits store each color value of a pixel. Scans can be 16-bit; HPM converts them to 8-bit (256 levels per color), which is enough for viewing and what most programs expect. *See also* Step 4.

**DPI**: dots per inch, the resolution stored in an image file. Step 4 keeps the scan's DPI (for example 1200) when converting bit depth.

**JPEG**: a compressed image format for viewing and the web. HPM's JPEGs are made from the processed TIFFs and carry the same metadata.

**JPEG quality**: how much detail a JPEG keeps, from 1 to 100; higher means bigger files. HPM uses 85 by default, set in the Step 6 and Step 7 windows.

**Opacity**: how strongly the watermark shows, from 0 % (invisible) to 100 % (solid). Set with the Step 8 slider; 30 % by default.

**TIFF**: the uncompressed archival image format of HSTL's scans. The master copy of each photo; the delivered TIFF is the original plus embedded metadata.

**Watermark**: the copyright image (`gui/Copyright_Watermark.png`) laid over restricted photos in Step 8, scaled to cover the whole photo without distortion.

## Text and character encoding

**cp1252**: the older Windows character set for Western languages. Text saved in cp1252 and read as UTF-8 (or the reverse) is the usual cause of mojibake.

**ftfy**: "fixes text for you", the Python library Step 3 uses to find mojibake and suggest the corrected text.

**Mojibake**: garbled characters caused by reading text in the wrong character set, for example `TrumanÃ¢â‚¬â„¢s` for `Truman’s`. Step 3 finds and fixes it before the text is embedded.

**UTF-8**: the character set that can store any letter or symbol. HPM reads and writes its CSV and IPTC text in UTF-8.

## The application

**CLI**: HPM's command-line interface, `hstl_framework.py` (commands `init`, `status`, `run`, `config`, `batches`, `batch`, `gui`). See [CLI_REFERENCE.md](CLI_REFERENCE.md). Most users use the GUI.

**ExifTool**: Phil Harvey's free program for reading and writing image metadata. HPM uses it to read bit depth (Step 4) and write IPTC (Step 5); a copy (`tools/exiftool.exe`) is built into HPM.exe.

**GUI**: HPM's main window: the batch list on the left, the eight steps, and the log. Started by HPM.exe, or `run.ps1`/`run.sh` from source.

**HPM**: HSTL Photo Metadata Framework, this application. Turns a batch of scanned TIFFs and an Excel spreadsheet of descriptions into TIFFs and web JPEGs with embedded metadata.

**HPM.exe**: the compiled Windows program, a single file built with PyInstaller and published on the project's GitHub Releases page. Needs no Python install.

**HSTL**: the Harry S. Truman Presidential Library and Museum, whose AV Archives HPM was built for.

**Log**: a running record of what each step did. Shown in the main window (Ctrl+L pops it out); kept per batch, and in `~/.hstl_photo_framework/logs/`.

**Show Latest Version**: Help > Show Latest Version: shows the installed version and the newest release on GitHub. HPM does not update itself; download the new HPM.exe from the Releases page.

**Theme**: the window colors, chosen in Edit > Theme Selection: System Default, Light, Dark, Dracula, GitHub, Solarized Light, Solarized Dark.

**Zoom**: text and control size, 75 % to 200 % (Ctrl++, Ctrl+-, Ctrl+0 to reset).

## Testing and releases

**Acceptance tests**: the tests in `tests/acceptance/` that check each step's rules (date conversion, restricted detection, watermark compositing, …) and the built HPM.exe. Each run writes a report, for example `REPORT_HPM-Acceptance-Test-v1.9.3-2026-04-15.md`.

**CHANGELOG**: [CHANGELOG.md](../CHANGELOG.md), every release's changes, newest first, under headers like `## HPM [1.9.3] - 2026-04-15 0338 CST`.

**Release**: a numbered version of HPM.exe on GitHub (latest v1.9.3). HSTL staff install a release; they do not run the source.

**Test suite**: HPM's automated tests in `tests/` (unit, integration, GUI and acceptance), run with pytest before each release.
