# PLAN: A Generic Photo Metadata System Based on HPM

## D R A F T — for review by HSTL archivists and management

**Last updated:** 2026-12-11 1110 CST
**Tracking issue:** [#59 — Develop plan to create a generic photo metadata system based on HPM](https://github.com/juren53/HST-Metadata/issues/59)
**Applies to:** HPM (HSTL Photo Metadata Framework) v1.9.x
**Status:** Proposal only. No development work starts until HSTL archivists and management approve it.

---

## Contents

1. [Summary](#1-summary)
   - 1.1 [Background](#11-background)
2. [Goals and non-goals](#2-goals-and-non-goals)
3. [The HSTL guarantee](#3-the-hstl-guarantee)
   - 3.1 [Compiled HPM.exe as the HSTL baseline and isolation boundary](#31-compiled-hpmexe-as-the-hstl-baseline-and-isolation-boundary)
   - 3.2 [The HPM test suite as the safety net](#32-the-hpm-test-suite-as-the-safety-net)
4. [Where HPM is HSTL-specific today](#4-where-hpm-is-hstl-specific-today)
5. [Proposed approach: an institution profile](#5-proposed-approach-an-institution-profile)
6. [First-time setup and Edit > Preferences](#6-first-time-setup-and-edit--preferences)
7. [Options considered](#7-options-considered)
8. [Phased roadmap](#8-phased-roadmap)
9. [Risks](#9-risks)
10. [Decisions needed from HSTL](#10-decisions-needed-from-hstl)
11. [Next steps if approved](#11-next-steps-if-approved)

---

## 1. Summary

HPM was built for the Harry S. Truman Library (HSTL) AV Archives. Its 8-step workflow is spreadsheet to CSV, Unicode cleanup, TIFF bit-depth conversion, IPTC metadata embedding, JPEG conversion, resizing and watermarking. That workflow is not unique to HSTL. Other NARA Presidential Libraries process archival photographs in much the same way.

This plan proposes a way to let other libraries use HPM without a separate rewrite. The HSTL-specific parts (names, paths, the Credit line, the spreadsheet column mapping, the restriction and watermark rules) would move out of the program code and into a settings file called an **institution profile**. HSTL's profile would be built in and would reproduce today's behavior exactly. Another library would create its own profile the first time it starts the program, and could change it later under **Edit > Preferences**.

**HSTL should see virtually no change.** Section 3 sets out how that is guaranteed and checked.

### 1.1 Background

This plan follows a telecon in which HPM was presented to archivists from the Presidential Libraries. Several expressed interest in how HPM might be used at other Presidential Libraries.

Since then, HSTL AV archivists have held a telecon with archivists from the **Gerald R. Ford Presidential Library (GRFL)** to explore adapting HPM for GRFL's use. GRFL is therefore the most likely first library to try the generic edition (see Phase 5 in section 8 and question 4 in section 10). The exploration is at an early stage, and nothing has been agreed with GRFL.

---

## 2. Goals and non-goals

### Goals

- Let any Presidential Library (or similar archive) set up HPM for its own institution without changing program code.
- Remove hard-coded references to HSTL from the program logic (issue #59).
- Collect institution details at first startup, save them in the system config file, and make them editable under **Edit > Preferences** (issue #59).
- Keep one codebase, so fixes and improvements made for HSTL also benefit other libraries, and the reverse.

### Non-goals

- No change to HSTL's workflow, spreadsheets, output files or embedded metadata.
- No new processing steps, file formats or metadata standards as part of this work.
- No commitment by HSTL staff to support other libraries. That is a management decision (see section 10).
- No hosted or web service. HPM stays a desktop application that processes images locally.

---

## 3. The HSTL guarantee

Issue #59 sets the governing rule: **the new photo metadata system must not disrupt HSTL operations.**

Every phase of this work must meet the following conditions before an HSTL release:

1. **Same output.** A reference HSTL batch is processed with the current release and with the new build. For each image, the embedded metadata (an ExifTool dump of every tag) and the image files themselves must match. Only expected differences are allowed, such as processing timestamps and the program version string. Any other difference blocks the release.
2. **No new prompts for HSTL staff.** If an existing HSTL installation is detected (existing HPM settings or the `~/.hstl_photo_framework` folder), the HSTL profile is selected automatically. The first-time setup screen does not appear.
3. **Same names and places.** HSTL keeps the "HSTL Photo Metadata Framework" name, `C:\Data\HSTL_Batches`, its existing batches and batch registry, saved preferences (theme, zoom, data location) and log locations.
4. **HSTL can stay put.** HSTL can stay on the current v1.9.x release until the archivists have tested a new build and approved it. The contingency procedure (`PROCEDURE_HPM-Manual-Contingency-Workflow.md`) is unaffected.
5. **Phase by phase.** Each phase ships separately and is approved separately, so a problem can be found and rolled back before the next phase starts.

### 3.1 Compiled HPM.exe as the HSTL baseline and isolation boundary

HSTL processors run **HPM.exe**, a single compiled (PyInstaller) program published as a versioned GitHub Release (currently **v1.9.3**, released 2026-04-14). A compiled HPM.exe is self-contained: its program code, Python libraries and watermark image are fixed when it is built. Later changes to the source code, including all of the work in this plan, cannot change a copy of HPM.exe that is already installed. That makes the compiled program the main way to keep HSTL's baseline fixed and HSTL isolated from the generic system:

1. **Freeze the baseline.** At Phase 0, the current HSTL release (v1.9.3 HPM.exe) is named the **HSTL baseline**. A copy of it, with its SHA-256 checksum, is archived in a location HSTL controls, in addition to the copy on GitHub Releases.
2. **HSTL keeps running the baseline.** All generic-system work happens on a separate development branch. HSTL workstations keep running the baseline HPM.exe, and the generic work never reaches them. HPM only checks for updates when a user chooses Help > Check for Updates, so nothing is replaced automatically.
3. **Separate builds for HSTL and the generic system.** The generic edition is compiled as a separately named executable and published under its own release names, so HSTL staff cannot download it by mistake. HSTL releases continue as HPM.exe.
4. **The baseline is the yardstick.** The "same output" check above compares the reference batch processed by the baseline HPM.exe with the same batch processed by a candidate HSTL build.
5. **Upgrade only on approval, with instant rollback.** HSTL moves to a new HPM.exe only after the archivists approve it. The previous executable is kept, so going back means running the earlier HPM.exe. No reinstallation or data conversion is needed.

The planned Sigstore signing of release executables (`notes/PLAN_HPM-Sigstore-GitHub-implementation.md`) would add a way to confirm that a given HPM.exe is the approved build.

### 3.2 The HPM test suite as the safety net

HPM already has an automated test suite in `tests/`, with unit, integration, GUI and acceptance tests (about 780 tests in all). The acceptance tests were run against the v1.9.3 release and all 66 passed (`tests/acceptance/REPORT_HPM-Acceptance-Test-v1.9.3-2026-04-15.md`). They cover the compiled HPM.exe itself (that it was built correctly, contains the libraries it needs and carries the right version number), the bundled watermark and ExifTool, Step 1 spreadsheet validation (including the `HST - DRUPAL FIELDS` row), Step 2 CSV conversion, Step 5 metadata embedding and Step 8 watermarking. Many of these tests already describe HSTL's current behavior, which makes the suite a ready-made check on the HSTL guarantee:

1. **Record the baseline.** At Phase 0, the full suite is run against the baseline v1.9.3 HPM.exe and the report is archived with it. This records, test by test, what "correct for HSTL" means at the start of the project.
2. **HSTL tests are locked.** The existing tests that describe HSTL behavior (spreadsheet layout, column mapping, Credit line, restriction and watermark rules) keep running, unchanged, against the built-in HSTL profile. If generic-system work changes how HSTL is handled, they fail. These tests may be added to, but not changed to make a build pass. Any change to them needs archivist sign-off.
3. **Automate the "same output" check.** The reference-batch comparison in section 3 becomes a new acceptance test. It processes the reference batch with the baseline HPM.exe and with the candidate build, and reports any difference in embedded metadata or images. If the reference images cannot be published, the test reads them from a folder HSTL controls rather than from the repository.
4. **Prove the separation.** New tests run the same pipeline with a test profile for a fictional library. They check that the test profile's values are used, and that nothing from HSTL (the Truman Library Credit line, the HSTL watermark, `C:\Data\HSTL_Batches`) appears in its output.
5. **Release gate.** No HSTL HPM.exe is released unless the full suite passes. Its acceptance report is saved in `tests/acceptance/`, as was done for v1.8.7 and v1.9.3, and is given to the archivists with the build for approval.

---

## 4. Where HPM is HSTL-specific today

A review of the v1.9.3 source found the following HSTL-specific items. They fall into two groups: **cosmetic**, which only affects names and locations, and **policy**, which affects the metadata or images HPM produces.

### 4.1 Identity and branding (cosmetic)

| Item | Where | Current value |
|---|---|---|
| Application name, window title, About box | `gui/hstl_gui.py`, `gui/main_window.py`, `hstl_framework.py` | "HSTL Photo Framework" / "HSTL Photo Metadata Framework" |
| Saved-settings key (Windows registry) | `QSettings("HSTL", "PhotoFramework")`, used in about 10 files | Organization "HSTL" |
| Per-user config and log folder | `gui/hstl_gui.py`, `gui/main_window.py`, `utils/batch_registry.py` | `~/.hstl_photo_framework/` |
| Taskbar app ID, single-instance lock file | `gui/hstl_gui.py` | `com.hstl.hpm`, `hstl_photo_framework.lock` |
| Launcher, desktop shortcut, installer text | `launcher/` | "HSTL Photo Metadata System" |
| Package name, file names | `pyproject.toml`, `hstl_framework.py`, `hstl_gui.py` | `hstl-photo-framework` |
| Documentation | `docs/`, `README.md` | Written for HSTL staff |

### 4.2 Default locations (cosmetic)

| Item | Where | Current value |
|---|---|---|
| Default batch folder | `hstl_framework.py`, `gui/dialogs/new_batch_dialog.py`, `gui/dialogs/set_data_location_dialog.py` | `C:\Data\HSTL_Batches` |
| Default project name | `config/settings.py` | `HSTL_Photo_Project` |

### 4.3 Metadata and image policy (affects output)

| Item | Where | Current behavior |
|---|---|---|
| **Credit line** | `gui/dialogs/step5_dialog.py` | IPTC Credit is always written as `Harry S. Truman Library`, whatever the spreadsheet says |
| **Spreadsheet layout** | `g2c.py` | A row containing `HST - DRUPAL FIELDS` must appear in the first 5 rows. It marks the row that holds the field labels |
| **Column-to-IPTC mapping** | `g2c.py` | Title → Headline; Accession Number → ObjectName; Restrictions → CopyrightNotice; Scopenote → Caption-Abstract; Related Collection → Source; Source Photographer → By-line; Institutional Creator → By-lineTitle |
| **Required spreadsheet headers** | `config/settings.py`, `tools/file_manager.py` | The 7 HSTL field labels above |
| **Date Created source columns** | `g2c.py` | Built from HSTL catalog export columns (`productionDate…`, falling back to `coverageStartDate…`) |
| **Restriction rule** | `gui/dialogs/step8_dialog.py` | Watermark if CopyrightNotice contains "restricted" but not "unrestricted" |
| **Watermark image** | `gui/Copyright_Watermark.png` | HSTL's watermark artwork, bundled with the program |

### 4.4 Support and update channels (cosmetic, but matters for distribution)

| Item | Where | Current value |
|---|---|---|
| Update check, self-update | `gui/main_window.py`, `utils/git_updater.py` | GitHub `juren53/HST-Metadata` releases |
| Help menu links (User Guide, Changelog, Issue Tracker) | `gui/main_window.py` | Links into the `juren53/HST-Metadata` repository |

### 4.5 Already generic

Most of HPM already works for any institution: the 8-step pipeline, batch management, TIFF bit-depth conversion, Unicode and mojibake cleanup, JPEG conversion and resizing, the watermarking engine itself, logging, themes and the delivery package. These need no change beyond the items above.

### 4.6 Embedded thumbnail image (HSTL's AV workflow)

HSTL's AV Archives workflow also embeds a **thumbnail image** in each file as metadata. HSTL uses a photograph of **Harry S. Truman at the podium**, with "Harry S. Truman Library" printed across the bottom. The accession number is drawn onto each copy before it is embedded. This is currently done by the companion HSTL Audio framework (`HST-Metadata-Audio` repository, Step 4, "Album Art Embedding"). Its default image is `assets/TrumanSpeakingAlbumArt_ArialYellow.png`. HPM's photo steps do not embed this image.

The thumbnail is part of HSTL's identity, in the same way as the Credit line and the watermark:

- **It stays with HSTL.** The Truman-at-the-podium image is used only by the HSTL profile. It is not shipped with the generic edition.
- **Each library makes its own.** Another Presidential Library needs to develop its own thumbnail image, for example a well-known photograph of its President with the library's name, and must hold the rights to use it. The profile records which image to use (section 5.1). The program adds the accession number to it as it does today.
- **A placeholder in the generic edition.** The generic edition includes a plain placeholder image that clearly says it should be replaced, so that no library publishes files with a blank thumbnail or another library's image by mistake.

---

## 5. Proposed approach: an institution profile

### 5.1 What the profile holds

An **institution profile** is one human-readable settings file (YAML, the format HPM already uses for configuration) that holds everything in section 4 that differs between libraries.

| Section | Example settings |
|---|---|
| Identity | Full institution name, short code (for example `HSTL`), display name for the application |
| Locations | Default batch folder |
| Metadata defaults | Credit line; whether Credit always uses the profile value (HSTL's current behavior) or the spreadsheet's value when one is present |
| Spreadsheet mapping | Marker text for the label row (for HSTL, `HST - DRUPAL FIELDS`), the column-label → IPTC field table, required headers, date source columns |
| Restriction and watermark | Which field to check, which words mean "restricted" or "unrestricted", watermark image file, default opacity |
| Thumbnail image | The image embedded as a thumbnail (for HSTL, Truman at the podium; see section 4.6), plus the font, color and position of the accession number drawn on it |
| Support links | Where to check for updates, user guide, issue tracker (or none) |

The HSTL profile would contain exactly the values the program uses today. That is what makes the guarantee in section 3 possible.

Illustrative only. The final format would be settled during development:

```yaml
institution:
  name: "Harry S. Truman Library"
  short_code: "HSTL"
  app_display_name: "HSTL Photo Metadata Framework"
locations:
  default_batch_folder: 'C:\Data\HSTL_Batches'
metadata:
  credit: "Harry S. Truman Library"
  credit_overrides_spreadsheet: true
spreadsheet:
  label_row_marker: "HST - DRUPAL FIELDS"
  field_map:
    "Title": "Headline"
    "Accession Number": "ObjectName"
    "Restrictions": "CopyrightNotice"
    # ...
watermark:
  check_field: "CopyrightNotice"
  restricted_words: ["restricted"]
  unrestricted_words: ["unrestricted"]
  image: "Copyright_Watermark.png"
  default_opacity: 0.30
thumbnail:
  image: "TrumanSpeakingAlbumArt_ArialYellow.png"   # HST at the podium
```

### 5.2 Where it is stored

- **System config file.** As issue #59 asks, the active profile is stored in the per-user config folder alongside HPM's other settings. HSTL keeps its existing folder.
- **Per-batch record.** When a batch is created, a copy of the profile settings it used is saved with the batch (in its `project_config.yaml`). This records how each batch's metadata was produced, even if the profile changes later, which is good archival practice.
- **Shareable file.** A profile can be exported to a file and imported on another workstation. A library sets it up once and gives the same file to every processor, so everyone produces consistent metadata.

### 5.3 What does not go in the profile

Processing settings that already live in HPM's configuration (JPEG quality, resize dimensions and similar) stay where they are. The profile only holds what differs between institutions.

---

## 6. First-time setup and Edit > Preferences

### 6.1 First-time setup (new installations at other libraries)

When no existing settings are found, a short setup screen asks for:

1. **Institution**: full name and short code.
2. **Credit line**: defaults to the institution name.
3. **Default batch folder**: suggests `C:\Data\<short code>_Batches`.
4. **Spreadsheet mapping**: choose one of:
   - *Import a profile file* (recommended once a library has set one up),
   - *Start from the HSTL mapping* and edit it, or
   - *Map columns from a sample spreadsheet*: the user opens one of their own spreadsheets and matches each column to an IPTC field.
5. **Watermark**: choose a watermark image and the words that mark a restricted image, or turn watermarking off.

Every answer can be changed later.

### 6.2 Edit > Preferences

A Preferences dialog under the **Edit** menu, with one tab for each profile section, plus:

- **Import profile…** and **Export profile…**
- **Validate against a spreadsheet…**: checks a sample spreadsheet against the mapping before a batch is run.
- A notice that changes apply to new batches only, and do not change batches already processed.

HSTL users would see this dialog filled with HSTL's values. Whether HSTL wants the profile locked against accidental edits is listed as a decision in section 10.

---

## 7. Options considered

| Option | Description | Impact on HSTL | Long-term cost | Recommendation |
|---|---|---|---|---|
| **A. Separate copy (fork)** | Copy HPM into a new project and strip out HSTL references there | None at first | High: two programs to maintain; fixes must be made twice and the copies drift apart | Not recommended |
| **B. One codebase, institution profiles** | Make HPM itself configurable; HSTL becomes the built-in default profile | Very low, checked by the output comparison in section 3 | Low: one program, one set of fixes | **Recommended** |
| **C. Generic engine plus thin HSTL edition** | Split HPM into a reusable library and a separate HSTL front-end | Moderate: a larger restructuring of HSTL's tool | Medium | Possible later if many libraries adopt it, but not as a first step |

Option B gives other libraries the benefit of everything HSTL has already built and tested, and keeps HSTL's tool, process and outputs unchanged.

---

## 8. Phased roadmap

Each phase is approved, built, compared against the reference batch (section 3) and released separately. Sizes are rough relative estimates for planning, not commitments.

| Phase | Scope | Change visible to HSTL | Size |
|---|---|---|---|
| **0. Review** | This plan is reviewed by HSTL archivists and management. Open decisions (section 10) are answered. The v1.9.3 HPM.exe is archived as the HSTL baseline (section 3.1). A reference HSTL batch is processed with it and the outputs are archived. The full test suite is run against it and the report is archived (section 3.2) | None | Small |
| **1. Groundwork** | Add the institution profile with HSTL values built in. Move names, default paths and the settings key behind it. Add the automated output comparison and the fictional-library test profile to the test suite (section 3.2) | None | Small to medium |
| **2. Metadata policy** | Move the Credit line, spreadsheet mapping, required headers, date columns and restriction/watermark rules into the profile. Save a profile copy with each new batch | None. Output must be identical | Medium |
| **3. Setup and Preferences** | First-time setup screen, Edit > Preferences dialog, profile import/export, spreadsheet validation | A new Preferences menu item | Medium |
| **4. Generic edition** | Neutral product name and icon for non-HSTL installs, generic documentation and quick start, sample profile and spreadsheet, a placeholder thumbnail image (section 4.6), configurable update and help links | None. HSTL keeps its name | Medium |
| **5. Pilot** | One other Presidential Library trials the generic edition on a small batch and gives feedback. GRFL is the likely candidate (section 1.1) | None | Depends on the pilot library |

HSTL can stop after any phase. Phases 1 and 2 also benefit HSTL on their own: the mapping and Credit line could then be changed without a code release, if HSTL's catalog fields ever change.

---

## 9. Risks

| Risk | Mitigation |
|---|---|
| An HSTL output changes without anyone noticing | Automated comparison of every embedded tag and image against the archived baseline before each release (section 3). HSTL keeps running the baseline HPM.exe until a new build is approved (section 3.1). The existing HSTL tests stay locked and must pass before any release (section 3.2) |
| HSTL staff face new prompts or a changed workflow | Existing installations are detected automatically and the setup screen is skipped. Names, paths and menus stay the same |
| Other libraries' spreadsheets look very different from HSTL's (for example, a different catalog system or no label row) | Find out early: a GRFL sample spreadsheet is the first test (section 11, step 2). The mapping-from-sample-spreadsheet option and the configurable label-row marker are meant to cover this. Some layouts may need a later enhancement |
| HSTL staff become the help desk for other libraries | Agree on support boundaries before any outside release (section 10, Q2) |
| NARA IT or security approval rules differ between libraries (for example, unsigned executables or ExifTool installation) | Document requirements. HPM's existing portable and installer options are already designed for restricted Windows environments |
| Watermark artwork, the Truman thumbnail or HSTL wording ends up in another library's files | The HSTL watermark image, the Truman-at-the-podium thumbnail and the Credit line are used only by the HSTL profile. The generic edition ships with no institution artwork |

---

## 10. Decisions needed from HSTL

**For management**

1. **Approval to proceed.** May development time be spent on Phases 1–2, which have no visible change for HSTL? On Phases 3–5?
2. **Support and ownership.** If another library adopts the tool, who supports it? Is HSTL willing to be named as the originator? Should outreach go through the NARA Office of Presidential Libraries or directly to individual libraries?
3. **Distribution and licensing.** HPM is currently published on a personal GitHub account and marked with an MIT license in `pyproject.toml`. Is that acceptable for sharing with other libraries, or does NARA require a different home, license or review? Where should the generic edition's executables be published, so that they stay separate from HSTL's HPM.exe releases?
4. **Pilot partner.** GRFL has already explored adapting HPM with HSTL AV archivists (section 1.1). Should GRFL be invited to be the pilot library, and on what terms (for example, time HSTL staff can give, and how feedback and problems are reported)?

**For archivists**

5. **Baseline batch.** Which recent HSTL batch should serve as the reference for the "same output" check? Can its images be kept in the repository as test data, or must they stay in a folder HSTL controls?
6. **Profile lock.** Should HSTL's profile be locked (read-only in Preferences), or editable by processors?
7. **Credit line rule.** Today Credit is always "Harry S. Truman Library", whatever the spreadsheet says. Should that stay HSTL's rule? (It will remain the default either way.)
8. **What generalizes.** Which HSTL practices are worth offering to other libraries as recommended defaults (for example, the restriction wording and the watermark rule), and which are purely local?
9. **Thumbnail guidance.** What advice should HSTL give other libraries on choosing their own thumbnail image (for example, size, the rights needed and the placement of the library name)?

---

## 11. Next steps if approved

1. Record the answers to section 10 in issue #59.
2. If management agrees, ask GRFL for a sample spreadsheet (without restricted content) and a short description of its photo workflow. This tests the institution-profile approach against a second library's real data before development starts (see the spreadsheet risk in section 9).
3. Archive the v1.9.3 HPM.exe and its checksum as the HSTL baseline, along with the reference batch outputs and the full test suite report produced with it.
4. Open separate issues for Phases 1 and 2 (no visible change for HSTL), and start there.
5. Revisit Phases 3–5 after Phase 2 is released and confirmed at HSTL.

---

*This is a planning document. It describes proposed work and makes no change to HPM.*
