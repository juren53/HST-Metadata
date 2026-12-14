# HPM History: From Google Sheets to Excel Spreadsheets

Updated: 2026-12-13 1915 CST

From October 2025 to January 2026, HPM read each batch's photo metadata from a Google Sheet through Google's APIs, signing in with OAuth. On 2026-01-16 (v0.1.7) it moved to Excel spreadsheets read from the batch folder, and all Google code and dependencies were removed. This document keeps a record of the Google Sheets work, why HPM moved away from it, and where its files and code can still be found.

For today's terms, see [GLOSSARY_HPM-domain.md](GLOSSARY_HPM-domain.md), which has a "Retired terms" group for the Google-era words.

## 1. The Google Sheets workflow (October 2025 to January 2026)

HSTL catalogers describe each batch of photos in a spreadsheet, one row per photo. In the Google era:

- **Step 1, "Google Worksheet Preparation"** (later "Google Worksheet Completed"): the user pasted the spreadsheet's Google URL into the Step 1 window, which saved it in the batch configuration as `worksheet_url`.
- **Step 2, CSV conversion:** `g2c.py` ("Google to CSV") used the Google Sheets API to read the sheet and wrote `export.csv`, applying the same mapping row and IPTC field names HPM still uses.
- **Signing in:** the first run opened a browser for an OAuth 2.0 Google sign-in. HPM needed an OAuth client secret file from a Google Cloud project in its folder, and saved the sign-in as token files (`token_sheets.pickle`, `token_drive_sheets.pickle`) for later runs.
- **Dependencies:** `google-auth`, `google-auth-oauthlib`, `google-auth-httplib2`, `google-api-python-client` and `gspread`.

### Scope of the Google work

| Piece | What it did | Where it is now |
| :--- | :--- | :--- |
| Early converters (`google-to-csv.py` and versions) | Google Sheet to CSV, before the framework existed | [`Version-2/dev/`](../../dev/) and [`Version-2/dev/archive/`](../../dev/archive/) |
| Google Sheets type detection and conversion module (`google_sheets_utils.py`) | Detected whether a Google link pointed to a native Google Sheet or to an **Excel file stored in Google Drive**, and converted Excel files to Google Sheets with the Drive API | [`Version-2/dev/`](../../dev/), described in [README_Google Sheets Type Detection and Conversion Module.md](<../../dev/README_Google Sheets Type Detection and Conversion Module.md>) |
| `g2c.py` with Google APIs | Step 2: read the sheet (or the Drive file, converting it first), wrote `export.csv` | Last Google version: [`g2c.py` at tag v0.1.5e](https://github.com/juren53/HST-Metadata/blob/v0.1.5e/Version-2/Framework/g2c.py). The current `g2c.py` reads Excel and keeps the name |
| Step 1 URL dialog | Took and saved the Google URL (added 2025-12-07) | Replaced by the Excel file picker in v0.1.7 |
| Google Form generator (`form_generator.py`) | Google Forms integration, added 2026-01-04 | [`archive/Google_form/`](../archive/Google_form/), with a [deprecation note](../archive/Google_form/README_DEPRECATION.md) |
| `download_google_sheet.py` | Downloads a Google Sheet | [`Version-2/archive/`](../../archive/) |
| Credentials setup guide | How to place the client secret and token files, and sign in the first time | [CREDENTIALS_SETUP.md](CREDENTIALS_SETUP.md) (obsolete) |
| Permission fix note | What to do about "403 The caller does not have permission" from the Sheets API | [archive/FIX_Google-Sheet-Auth-problem.md](../archive/FIX_Google-Sheet-Auth-problem.md) |
| Valid URL guide | How to get a Google Sheets URL HPM accepts | [How-to-create-a-Valid-Google-Sheets-URL.md](../../dev/How-to-create-a-Valid-Google-Sheets-URL.md) |
| Test sheet list | Links to the Google test spreadsheets, Test 3 to Test 8 | [LIST_GoogleWorksheets_URLs.md](../../LIST_GoogleWorksheets_URLs.md) |
| Cleanup tool | Deletes the leftover Google token and client secret files from an installation | [tools/cleanup_google_auth.py](../tools/cleanup_google_auth.py) |
| Issues | [#34](https://github.com/juren53/HST-Metadata/issues/34) "Improve the Google Worksheet connection to HSTL system"; [#42](https://github.com/juren53/HST-Metadata/issues/42) "Need to test for a valid Google Sheet URL before saving in Step 1". Both closed 2026-01-21 as no longer relevant after the move | GitHub |

## 2. Why HPM moved to Excel

### What the record shows

- **The spreadsheets were Excel files to begin with.** HSTL's cataloging spreadsheets are Excel workbooks (`.xlsx`). In Google Drive they open in Google Sheets but are not native Google Sheets, and the Sheets API cannot read them. HPM had to detect this and convert each one into a new Google Sheet through the Drive API, which needed full read/write Drive access. The type detection module was written for exactly this problem.
- **It kept failing at that point.** On 2026-01-15, Step 2 stopped with "This is an Excel Spreadsheet and needs to be saved as a Google Sheet to process HSTL data", and the GUI crashed ([#42](https://github.com/juren53/HST-Metadata/issues/42)). The migration plan was written the next day.
- **Access errors.** If the spreadsheet was not shared with the Google account HPM signed in with, the Sheets API returned "403 The caller does not have permission". The fix was to share the sheet or delete the token files and sign in again ([fix note](../archive/FIX_Google-Sheet-Auth-problem.md)).
- **Setup at every installation.** Each installation needed the OAuth client secret file next to the program and a browser sign-in on first use ([CREDENTIALS_SETUP.md](CREDENTIALS_SETUP.md)).
- **Connecting the sheet was a known pain point.** Issue [#34](https://github.com/juren53/HST-Metadata/issues/34) asked to make it easier to connect the worksheet and to show Google errors in Step 1.

### Benefits the migration plan expected

From [PLAN_HPM-move-to-XLSX-spreadsheet.md](../notes/PLAN_HPM-move-to-XLSX-spreadsheet.md), "Benefits of Migration":

- **Offline processing:** no internet connection needed.
- **Faster:** reading a local file instead of calling an API.
- **More secure:** no OAuth tokens or API keys to store or protect.
- **Simpler deployment:** no Google Cloud project, API setup or sign-in.
- **Fewer dependencies and simpler code:** five Google libraries and the sign-in code removed.
- **Easier testing:** no Google API to imitate in tests; no API limits or quotas.

The plan also kept the part that mattered: the mapping row and the column-to-IPTC mapping were to be preserved exactly, so the metadata HPM embeds did not change.

## 3. The migration (2026-01-16)

Done in one day on the `feature/excel-migration` branch, following the plan's four phases:

| Phase | Change | Commit |
| :--- | :--- | :--- |
| Plan | Migration plan and branch notes ([README_Excel-Migration.md](../notes/README_Excel-Migration.md)) | `c7a1345`, `da48e6a` |
| 1 | `g2c.py` reads the Excel file from `input/spreadsheet/`; new Excel file management and validation | `cf8a559`, `46653e5` |
| 2 | Step 1 becomes an Excel file picker that validates and copies the spreadsheet; Google wording removed from the GUI | `1cef124` |
| 3 | Google libraries removed from `requirements.txt`; `openpyxl` and `xlrd` added; settings updated | `d5d1ca9` |
| 4 | Release v0.1.7, "Excel Migration" | `7abd4ca` |

Follow-up work: the Google Form code moved to `archive/` (2026-01-22, `f2c361b`), the user guide rewritten for Excel (v0.1.7h, `f2883d9`), about 59 lines of leftover Google code removed from `g2c.py` (v0.1.7m), and Google references removed from `README.md` and `INSTALLATION.md` (v1.9.0). In v1.9.0 the converter also stopped assuming the mapping row is row 3: it now looks in rows 1–5 for the cell `HST - DRUPAL FIELDS`.

## 4. Where to find the Google version

- **Tag [`v0.1.5e`](https://github.com/juren53/HST-Metadata/tree/v0.1.5e)** (2026-01-15): the last release that used Google Sheets.
- **Branch `feature/excel-migration-backup`**: the migration's backup branch, kept on GitHub.
- **Git history** before commit `46653e5`: every Google-era file, including the original `g2c.py`, Step 1 and Step 2 dialogs.

## 5. Words from the Google era

These still appear in old notes, commit messages and code names:

- **`g2c.py`:** still the Step 2 converter, though it now reads Excel. The "g" is from Google.
- **Google Worksheet / Google Sheet:** the old Step 1 input, now the Excel spreadsheet.
- **`worksheet_url`:** the old Step 1 setting in the batch configuration.
- **OAuth, client secret, token:** the Google sign-in and the files that stored it. HPM no longer signs in to anything.
- **"Excel Spreadsheet Download":** the Step 1 label after the move, because catalogers download the spreadsheet to give it to HPM.
