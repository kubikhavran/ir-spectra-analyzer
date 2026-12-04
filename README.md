# IR Spectra Analyzer

[Česká verze](README.cs.md)

IR Spectra Analyzer is a desktop program for the interpretation of infrared spectra. It
opens spectra saved by Thermo Fisher OMNIC, helps you mark the peaks and assign them to
vibrations, compares the spectrum with the structure you expect, searches a library of
reference spectra and writes the result into a PDF report or into a few lines of text for
a protocol. I wrote it for routine work in a chemistry laboratory, where the alternative
was to print the spectrum and annotate it by hand.

The program works offline. The only function that uses the network is the optional import
of reference spectra from the NIST WebBook.

![Main window](docs/screenshots/main-window.png)

---

## Contents

- [What the program does](#what-the-program-does)
- [Installation](#installation)
- [A first session](#a-first-session)
- [The main window](#the-main-window)
- [Working with a spectrum](#working-with-a-spectrum)
- [Peaks](#peaks)
- [Vibrations](#vibrations)
- [Structures and the molecule editor](#structures-and-the-molecule-editor)
- [Interpretation: functional groups and the summary](#interpretation-functional-groups-and-the-summary)
- [Reference library and matching](#reference-library-and-matching)
- [Reports and export](#reports-and-export)
- [Batch processing](#batch-processing)
- [Projects](#projects)
- [Language, appearance and layout](#language-appearance-and-layout)
- [Keyboard shortcuts](#keyboard-shortcuts)
- [File formats](#file-formats)
- [Limits and things to know](#limits-and-things-to-know)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [License and acknowledgements](#license-and-acknowledgements)

---

## What the program does

The program reads spectra saved as OMNIC `.spa` or as JCAMP-DX (`.jdx`, `.dx`). Peaks are
found automatically, with a sensitivity slider, or marked by hand, and each peak can be
assigned one or more vibrations from a library of about 330 band ranges. The library can be
edited and extended with your own entries.

A built-in molecule editor lets you draw the structure of the sample. The drawn structure is
used in two ways: the vibration list can be reduced to the bands that the groups of that
structure can show, and each of those groups is checked against the spectrum. Independently
of any structure, the program ranks the functional groups it finds in the spectrum and gives
a summary that combines these groups, the library matches and your own assignments.

Reference spectra are kept in a local library, which you fill from your own files or from
the NIST WebBook. A spectrum can be searched against it, and the assignments of a similar
spectrum that you have already evaluated can be copied over.

The result leaves the program as a PDF report (three page layouts), as a CSV or Excel file,
as a PNG or SVG image of the spectrum, or as the line of text in which peaks are listed in
an experimental protocol. Folders of spectra or projects can be processed in one go.
The interface, including the dialogs, is available in English and Czech, and it comes
in a dark and a light appearance.

---

## Installation

### Windows: installer

This is the simplest way and needs no knowledge of Python.

1. Open the [Releases page](https://github.com/kubikhavran/ir-spectra-analyzer/releases/latest).
2. Download `IR-Spectra-Analyzer-Setup-<version>.exe`.
3. Run it and follow the wizard. It creates a Start Menu entry and, if you tick it, a
   desktop shortcut. It also registers `.irproj` files with the program and adds it to the
   *Open with* list of `.spa` files, without taking over OMNIC as the default program.
4. Start **IR Spectra Analyzer** from the Start Menu.

The installer is not code-signed yet, so Windows SmartScreen may show "Windows protected
your PC". Click **More info** and then **Run anyway**.

To uninstall, use *Settings → Apps → Installed apps → IR Spectra Analyzer*. Your library and
settings stay in your user folder (see [Where the program keeps its data](#where-the-program-keeps-its-data))
and are used again after a reinstall.

### macOS: disk image

1. Open the [Releases page](https://github.com/kubikhavran/ir-spectra-analyzer/releases/latest).
2. Download `IR-Spectra-Analyzer-<version>-arm64.dmg`. It is built for Macs with Apple
   Silicon. For an Intel Mac, build the program from source (next section).
3. Open the disk image and drag **IR Spectra Analyzer** into **Applications**.
4. Eject the disk image and start the program from Launchpad or Spotlight.

The application is not signed, so macOS may refuse the first start with "cannot be opened
because it is from an unidentified developer" or "is damaged and can't be opened". In
Finder, open **Applications**, right-click (or Control-click) the program, choose **Open**
and confirm. This is needed only once. The same can be done in Terminal:

```bash
xattr -rd com.apple.quarantine "/Applications/IR Spectra Analyzer.app"
```

### Linux, Intel Macs and running from source

There is no installer for these systems, but the program runs from source on all of them.

You need Python 3.11 or newer and git. PySide6 is deliberately limited to versions below
6.12, because 6.12.0 aborts the program under Python 3.11 after a number of label redraws.
The first installation downloads a few hundred megabytes (Qt, RDKit, Matplotlib,
SpectroChemPy) and needs about 400 MB of disk space.

With [uv](https://github.com/astral-sh/uv):

```bash
git clone https://github.com/kubikhavran/ir-spectra-analyzer.git
cd ir-spectra-analyzer

uv venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
uv pip install -e .
```

With plain pip:

```bash
git clone https://github.com/kubikhavran/ir-spectra-analyzer.git
cd ir-spectra-analyzer

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e .
```

Start the program from the activated environment:

```bash
python main.py                     # or: ir-spectra
python main.py path/to/spectrum.spa    # starts with a file already open
```

Use `pip install -e ".[dev]"` instead if you also want the test and development tools
(see [For developers](#for-developers)).

On a minimal Debian or Ubuntu system Qt may need a few system libraries:
`sudo apt install libegl1 libgl1 libxkbcommon0 libdbus-1-3`. If Qt reports that it cannot
load the "xcb" platform plugin, install `libxcb-cursor0` as well.

### Updating

Install the newer installer or disk image over the old version. Settings, library and
projects are kept. When running from source, update with `git pull` and then repeat the
`pip install -e .` step.

### Where the program keeps its data

Everything the program stores about you lives in one folder, `.ir-spectra-analyzer` in your
home directory (on Windows `%USERPROFILE%\.ir-spectra-analyzer`):

| File | Content |
|------|---------|
| `projects.db` | SQLite database: the reference library and the vibration library, including your own entries |
| `settings.json` | preferences, recent files, window layout, report presets, saved groups and edited structure templates |

Your `.irproj` files are stored wherever you save them. To make a backup, copy the folder
while the program is closed. To start from scratch, close the program and rename the
folder.

---

## A first session

The repository contains a few sample spectra in `tests/fixtures`. `atrcor.spa`, an ATR
spectrum of methanol, is a good one to try.

1. **Open the spectrum.** *File → Open Spectrum* (`Ctrl+O`), or drop the file on the
   window. The plot appears and the *Metadata* tab on the right shows what was read from
   the file header.
2. **Find the peaks.** Click **Detect Peaks** in the toolbar. If there are too many or too
   few, move the **Sensitivity** slider next to the button; right after a detection the
   peaks are recalculated while you drag it.
3. **Assign vibrations.** Select a peak, either by clicking its label in the plot or by
   clicking its row in the *Peaks* table at the bottom. A click on a vibration in the list
   on the left only shows the range where it can appear. Double-click it (or press
   `Enter`) to assign it to the selected peak.
4. **Draw the structure.** Open the *Structure* tab on the right and double-click the
   empty area. Draw the molecule, or paste a SMILES, and confirm with *OK*. In the
   vibration list on the left, switch the arrangement to **By the drawn structure**: only
   the vibrations that the groups of your molecule can show are listed, and their bands
   are marked at the top of the spectrum.
5. **Look at the interpretation.** The *Functional Groups* tab ranks the groups found in
   the spectrum and checks the groups of your structure against it. The *Consensus* tab
   gives a short summary.
6. **Compare with references.** If the library contains spectra, click **Match Spectrum**
   (`Ctrl+M`). The *Match Results* tab lists the most similar spectra and can draw one of
   them over yours.
7. **Export.** Click **Export** (`Ctrl+E`) and choose a PDF report, a CSV or Excel file or
   an image. *Copy IR text* above the peak table puts the peak list on the clipboard in
   the form used in protocols.
8. **Save the project.** *File → Save Project* (`Ctrl+S`) stores the spectrum, peaks,
   assignments, structure and metadata in one `.irproj` file, so that you can continue
   later exactly where you stopped.

---

## The main window

The window is made of the following parts, and all panels can be dragged to another place,
detached or closed. *View* brings a closed panel back, and *View → Reset Layout* restores
the original arrangement. The layout is remembered between sessions.

| Part | Where | What it is for |
|------|-------|----------------|
| Toolbar | top | open and save, undo and redo, tools, peak detection, baseline correction, library search, export |
| Plot | centre | the spectrum, the peak labels, the strip with view options above it |
| Vibration Presets | left | the vibration library, used to assign vibrations to peaks |
| Metadata | right | sample name, file identifier, operator and instrument (these four can be edited), and the date, client, order number and comment read from the file |
| Match Results | right | result of the search in the reference library |
| Functional Groups | right | ranked functional groups and the check of the drawn structure |
| Consensus | right | the combined summary of the analysis |
| Structure | right | the structure belonging to the spectrum |
| Peaks | bottom | table of the peaks and their assignments |
| Status bar | bottom | values under the pointer, number of peaks and assigned peaks, the intensity unit on screen, baseline state, hidden labels, language switch |

An empty window shows a start page with *Open Spectrum*, *Open Project* and the recently
used files. *File → New Window* (`Ctrl+Shift+N`) opens a second window, so that another
spectrum can stay open next to the first one. When you drop several files on a window, the
first one opens in it and each of the others in a window of its own.

---

## Working with a spectrum

**Opening.** *File → Open Spectrum* reads `.spa`, `.jdx` and `.dx`; *File → Open Project*
reads `.irproj`. You can also drop files on the window, use *File → Open Recent*, open a file
with the program from the file manager, or name the file on the command line.

**Tools.** Four tools are switched in the toolbar or with a key:

| Tool | Key | Use |
|------|-----|-----|
| Select | `S` | click a peak or its label to select it |
| Zoom | `Z` | drag a rectangle to zoom in |
| Pan | `P` | drag to move the view, the mouse wheel zooms |
| Add Peak | `A` | click a point of the spectrum to label it |

**View options.** Above the plot there are buttons for the wavenumber windows *Full*,
*4000–2000* and *2000–400*, and *Split view*, which shows the fingerprint region
(400–2000 cm⁻¹) expanded next to the rest. *Show as* redraws the spectrum as absorbance or
as transmittance; this changes only the display, not the data, and is offered only for
these two units. The *Display* menu switches the **crosshair**, a hairline that follows the
curve and shows the values under the pointer, and **Tidy labels**, which hides the labels
of weaker peaks where they would overlap. Hidden labels return when you zoom in, and
selected or assigned peaks are always shown.

**Baseline.** *Correct Baseline* subtracts a rubber-band baseline from an absorbance
spectrum. For a transmittance spectrum the baseline is divided out instead, so that the
result is still in per cent transmittance with the baseline at 100 %. The step can be undone
with `Ctrl+Z`.

**Undo.** Adding, deleting and assigning peaks, baseline correction and changes of the
structure can all be undone and redone (`Ctrl+Z`, `Ctrl+Y`). The Edit menu and the
tooltips of the toolbar buttons name the step.

---

## Peaks

**Detection.** *Detect Peaks* uses the peak finder of SciPy. The threshold is relative to
the intensity span of the spectrum itself, and the slider scales it from 1 to 10. Dips are
searched in transmittance spectra and maxima in absorbance spectra; which of the two
applies is read from the unit stored in the file. Peaks that already carry an assignment
are kept when you detect again. *Clear Peaks* removes all peaks and can be undone.

**By hand.** In the *Add Peak* tool a click labels exactly the point under the pointer,
which also allows marking shoulders and bands that lie a few wavenumbers apart. Hold `Ctrl`
to snap the label to the maximum of the band. `Shift`+click on a label deletes that peak,
and `Delete` removes the selected peaks.

**Labels.** Labels can be dragged. *Arrange Labels* staggers overlapping labels. The report
and the image export use the label positions as you see them on the screen.

**The peak table.** Each row shows the position, the intensity, the relative strength of
the band (vs, s, m, w) and the assigned vibrations. Double-click a row to edit the
vibration text of that peak. The editor offers the Greek letters and the sub- and
superscripts used in band names. *Copy all* puts the whole table on the clipboard and
*Copy IR text* copies the peak list as it is written in a protocol or a paper:

```
IR (cm⁻¹): 3340 (s, ν(OH)), 1715 (vs, ν(C=O)).
```

---

## Vibrations

The **Vibration Presets** panel contains about 330 band ranges, each with a name such as
`ν(C=O) ester` and a typical range in cm⁻¹. The list can be arranged in three ways:

- *Grouped by type*: collapsible sections for stretching, bending, out-of-plane,
  rocking and wagging, overtones, ring vibrations and protecting groups. The vibrations
  that fit the selected peak are gathered at the top.
- *Sorted by wavenumber*: one flat list.
- *By the drawn structure*: only the vibrations that the groups of the drawn structure can
  show, one coloured section per group.

The drop-down above the list limits it to the vibrations of one functional group, and the
filter field searches by name. A click on a vibration marks its range in the spectrum, as
long as *Show vibration range in spectrum* is ticked. To assign it to the selected peak,
double-click it, press `Enter` or use the **Assign to peak** button below the list. A peak
can carry several vibrations.

**Your own vibrations.** *Add custom vibration…* asks for a label, a range, a category and
an optional note, for example a literature reference. The range can be typed into the two
number boxes or set on the slider between them, which is drawn like the spectrum axis. In
the label field you can insert Greek letters, subscripts and superscripts. Every
vibration, built-in or custom, can be changed (right-click and *Edit…*, or `F2`) or deleted.
Renaming a vibration renames it on the peaks of the open project that carry it, and
*Reset built-in vibrations to defaults…* restores the shipped library without touching
your own entries.

**Where some of the bands come from.** 86 entries of the library were added after evaluating
spectra from the laboratory together with their structures. A band was accepted only if it
was assigned in at least three spectra at a consistent position and the group was present
in the structure. Each of these bands was then checked against public reference spectra from
the NIST WebBook (Coblentz Society collection) and against the literature, and thirteen
were dropped because the check contradicted them. The description of such an entry, shown as
a tooltip, says what supports it.

---

## Structures and the molecule editor

Each project can carry the structure of the sample. Double-click the structure panel to
open the editor, and draw the molecule or paste a SMILES into it (`Ctrl+V` works on the
canvas too). The structure is shown next to the spectrum, appears in the PDF report and in
the Excel export, and is used by the interpretation described in the next section.

![Molecule editor](docs/screenshots/molecule-editor.png)

### Drawing

The editor works with RDKit and needs no network. It has tools for single, double and
triple bonds, wedge, hash, wavy and bold bonds, carbon chains, rings, atoms and functional
groups. While the pointer is over an atom, a key changes the element (`C`, `O`, `N`, `S`,
`P`, `F`, `I`, `H`, `B`, `L` for Cl, `R` for Br), `+` and `-` change the charge, and
`Enter` opens a label field for a group. Over a bond, `1`, `2` and `3` set the order, `W`,
`H`, `U` and `B` set wedge, hash, wavy and bold, and `Del` removes it. The editor further has
a periodic table, charges, isotopes, radicals, rotation and flipping, *Clean 2D*, undo and
redo, a live bar with formula, molecular weight, exact mass and DBE, and the R/S and E/Z
labels. The *More* menu offers copying the SMILES, MOL block, InChI and InChIKey, copying
the drawing as an image, opening MOL and SDF files, saving a MOL file and showing all
hydrogens. A second tab shows and accepts the SMILES as text.

### Templates

The **Templates** page on the left holds more than forty ring templates (cycloalkanes,
benzene and fused systems, many heteroaromatic rings, saturated O and N rings, chairs and
sugars) and about thirty functional groups and protecting groups (`-OH`, `-COOH`, `-NO₂`,
`-CF₃`, `-OMe`, `-OAc`, `-Boc`, `-TBS`, `-TIPS`, `-Ts` and so on). Pick one and click an
atom or a bond to attach it, or an empty place to put it down. A group can also be dragged
out of an atom to set the direction of its bond. The templates can be edited: *Edit
template…* (or right-click a template) opens it for redrawing, and *Reset defaults*
restores the original ones.

### Salts and mixtures

Several molecules can be drawn side by side, for example an amine with HCl, sodium salts or
solvates. The info bar shows the formula of each component (`C₂H₇N · HCl`), the net charge,
the exact mass and the DBE. The **Salts** page adds common counter-ions and solvents.

### Copying parts, custom groups

Select atoms, press `Ctrl+C`, then `Ctrl+V` and click an atom: the copied part is attached
there through the atom it was originally bonded to.

The **Custom** page keeps your own groups. A group can be typed as an abbreviation
(`OMe`, `CO2Et`, `NHBoc`), as a condensed formula (`CH2CH2OH`) or as SMILES with `*` at the
attachment point, and then placed repeatedly on atoms. *Draw new…* opens the editor in a
group mode instead: draw the group and mark the atom it attaches through with the `*` tool.
A drawing without `*` is saved as a complete building block that is placed on its own.
Saved groups can be redrawn (*Edit drawing…*), removed, exported to a JSON file and imported
from one, which is the way to hand a set of groups to a colleague.

---

## Interpretation: functional groups and the summary

### Functional Groups

The tab ranks 68 functional groups and structural motifs, such as carbonyl compounds,
amides, alcohols, amines, aromatic substitution patterns, alkene types and alkyl chains.
For each group it shows the matched and the missing diagnostic bands, the sources, and the
suggested vibrations for the selected peak, which you can assign with one click. The bands
can be highlighted in the spectrum while the tab is in front.

For 50 common groups the score comes from a small neural network trained on public spectra
of the NIST WebBook (Coblentz Society collection) whose structures are known: solids, films,
neat liquids, mulls and solutions, but no gas-phase spectra. A group counts as found at 55 %. The remaining, rarer
groups are judged only by their band windows and are shown as *possible* at most. On 1,402
public spectra that were kept out of the training, the analysis reported 4.8 groups per
spectrum while 4.4 were actually present; 71 % of the reported groups were right and 78 %
of the groups present were found. Judging by band windows alone, it had reported 8.3
groups per spectrum, 15 % of them right, and found 28 %. These figures describe clean
reference spectra, so treat the result as a hint and not as a verdict.
`tools/train_fg_model.py` documents how the model was made and `tools/fg_benchmark.py`
repeats the measurement on any folder of spectra with known structures.

### Structure check

When the project has a structure, the tab also compares the groups of that structure with
the spectrum and marks each as found, uncertain or not seen. It lists strong bands that the
structure does not explain, with the usual suspects: residual chloroform or methanol from a
cast film, water in a KBr pellet, atmospheric CO₂, an unexpected carbonyl or O–H band.

### Vibrations of the drawn structure

The structure is read the way a chemist would name its parts. More than 120 groups are
recognised: esters by type, lactones and lactams, amides, carbamates (Boc, Cbz, Fmoc),
ureas, imides, carbonates, anhydrides, acetals, azides, nitrates, oximes, amidines,
many heterocycles, sulfonamides, boronates, silyl groups, CF₃, t-Bu, OMe, alkene geometry,
benzene substitution patterns and more. An ether oxygen bonded to a C=O is recognised as an
ester, not as an ether next to a ketone, and an amine drawn next to its acid (`… .Cl`) as a
salt. The vibration list in the mode *By the drawn structure* shows exactly the vibrations
of these groups, and *Show the structure's bands in spectrum* draws their ranges as coloured
lanes at the top of the plot, in the same colours as the sections of the list.

### Consensus

The *Consensus* tab is a read-only summary. It combines the library matches, the functional
groups and your own assignments and shows the most consistent picture, the confirmed and
uncertain features, conflicts between the pieces of evidence and suggestions for what to
check next.

---

## Reference library and matching

The reference library is a set of spectra in the local database. *Database → Reference
Library…* opens it.

**Filling the library.**

- Drop `.spa` files or a whole folder on the dialog (subfolders are included), or use
  *Import File…*.
- *Choose Folder…* sets the library folder and *Sync Folder* imports new spectra from it.
- *Import Web Reference…* takes the address of a NIST WebBook IR page and imports that
  spectrum together with its state, sampling, path length and resolution. Such a reference
  has no local file, so *Open in Main Window* is not available for it.
- *Database → Add Current Spectrum to Reference Library* makes the open spectrum searchable
  without copying its file to the library folder, and *Auto-add Saved Projects to
  Reference Library* does the same each time you save a project.
- *Database → Batch Import References…* imports a whole folder.

**Managing it.** Select rows with `Shift` or `Ctrl`, then rename (`F2`), delete (`Delete`)
or open the spectrum in the main window (`Enter`); the description is edited by
double-clicking its cell. Up to five selected spectra are drawn over each other in the
preview. The footer shows the number of entries, the date range and the mix of units.

**Searching.** *Match Spectrum* (`Ctrl+M`) compares the spectrum with the library and
fills the *Match Results* tab. Each result has a score for the whole spectrum and a second
one for the skeleton (fingerprint) region only. A high skeleton score with a clearly lower
overall score is typical of the same compound with a different substituent, and the line
below the list names the bands that the two spectra do not share. A name filter above the
list limits the search, and *Only matches with a saved project* keeps the references that
you have already evaluated. A selected result can be drawn over the spectrum; the slider
sets its opacity. In the library dialog, *Find Similar to Current* ranks the library
against the open spectrum and *Find Similar to Selected* uses a library entry as the query.

**Taking over assignments.** *Database → Set Annotated Projects Folder…* names a folder
with projects you have already evaluated. If it contains a project with the same name as a
matched reference, **Apply assignments from match** copies its vibration assignments to the
nearest peaks of the open spectrum, fills only the peaks that have no assignment yet, and
copies the structure only if the open project has none. It is a quick way to start the
evaluation of a series of similar samples.

---

## Reports and export

**Export** (`Ctrl+E`) offers four things.

**PDF report.** The report contains the spectrum, the peak table with the assigned
vibrations, the metadata and the structure. It shows the part of the spectrum that is on
the screen at that moment, so zoom first if you want a detail. Three layouts are available
for the first page:

- the spectrum across the whole page, with the sample name and the structure inside the
  plot (the default),
- the spectrum inside the page margins,
- a single page with the spectrum at the top, and the metadata, the structure and a
  two-column peak table below it.

You can include or leave out the metadata, the peak table and the structure, split the
x-axis at 2000 cm⁻¹, and list all peaks instead of only the assigned ones. A combination
of these choices can be saved as a named preset (*Save Preset…*).

**CSV.** The complete analysis (metadata, peaks and spectrum side by side), the peak
table only, or the spectrum data only, which is the form for Origin, MestReNova or Python.
The decimal separator is a point or a comma.

**Excel (`.xlsx`).** The peaks with formatted numbers, a filter and shaded rows, the
spectrum, the metadata with the molecule beside it, and optionally a chart of the spectrum.

**Spectrum image.** PNG with 300 dpi or SVG. *Edit → Copy Spectrum Image*
(`Ctrl+Shift+C`) puts the same picture on the clipboard, ready to paste into a protocol or
slides.

Exports use the unit that is shown in the plot. *Edit → Copy IR Text* and the button
above the peak table copy the peak list for a protocol.

---

## Batch processing

The folder operations are in the *Database* menu. The three that create files ask for an
output folder and for what to do when a file already exists: skip it, overwrite it or rename
the new file.

| Command | Input | Result |
|---------|-------|--------|
| Batch Import References… | a folder (with subfolders) | the spectra are added to the reference library; files already imported from the same path are skipped |
| Batch Export PDF Reports… | a folder of `.spa` files | one PDF report per spectrum; peaks can be detected automatically |
| Batch Generate Projects… | a folder of `.spa` files | one `.irproj` per spectrum; peaks can be detected automatically |
| Batch Export Project PDFs… | `.irproj` files | one PDF report per project |

In *Batch Export Project PDFs…* you do not have to take the whole folder. *Choose Files…*
opens the system file dialog, where you select particular projects with `Ctrl`+click or
`Shift`+click; the dialog then lists all projects of that folder with only the chosen ones
ticked. *Choose Folder…* ticks all of them. The list can be filtered by name, *Select All*
and *Select None* act on the rows that the filter shows, and `Space` ticks or unticks the
highlighted rows. Only the ticked projects are exported. Two projects with the same name
never overwrite each other's PDF.

---

## Projects

A project (`.irproj`) holds the spectrum, the peaks with their assignments, the baseline
correction, the structure and the metadata. *File → Save Project* (`Ctrl+S`) writes to the
file that is open and asks for a name only the first time; *Save Project As…*
(`Ctrl+Shift+S`) saves under a new name. The program asks before closing a window with
unsaved changes.

The file is a single UTF-8 JSON document, readable and suitable for version control. In
outline it looks like this:

```json
{
  "format": "ir-spectra-analyzer-project",
  "version": 1,
  "project": {
    "name": "sample 12",
    "spectrum": { "wavenumbers": [...], "intensities": [...], "y_unit": "Absorbance", ... },
    "corrected_spectrum": null,
    "peaks": [ { "position": 1720.5, "intensity": 0.42, "vibration_labels": [...], ... } ],
    "smiles": "CC(=O)C",
    "mol_block": "...",
    "metadata": { "sample_name": "...", "operator": "...", "comments": "...", ... }
  }
}
```

---

## Language, appearance and layout

**Language.** The **CZ | EN** buttons at the right end of the status bar, or *View →
Language*, switch between Czech and English. The change takes effect at once. The windows are
rebuilt and keep the open spectrum, the peaks, the structure and unsaved edits; only the
undo history starts again. The default follows the operating system. Chemical names such as
vibrations and functional groups are data and are not translated.

**Appearance.** *View → Appearance* offers dark (the default), light, or following the
system. *Light spectrum background in dark mode* keeps the plot white with black axes while
the rest of the window is dark. Reports, spreadsheets and exported images are always light.

**Layout.** The arrangement of the panels is remembered; *View → Reset Layout* restores it.

---

## Keyboard shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+O` | open a spectrum (`.spa`, `.jdx`, `.dx`) |
| `Ctrl+S` | save the project (asks for a name the first time) |
| `Ctrl+Shift+S` | save the project under a new name |
| `Ctrl+Shift+N` | new window |
| `Ctrl+Z`, `Ctrl+Y` | undo, redo |
| `Ctrl+M` | match the spectrum against the reference library |
| `Ctrl+E` | export |
| `Ctrl+Shift+C` | copy the spectrum image to the clipboard |
| `S`, `Z`, `P`, `A` | Select, Zoom, Pan and Add Peak tool |
| `Delete` | delete the selected peaks |
| `Enter` | assign the highlighted vibration to the selected peak |
| `F2` | edit the highlighted vibration |

In the molecule editor, `Space` fits the drawing to the window, `Ctrl+C` and `Ctrl+V` copy
and paste parts, and the keys over atoms and bonds are described in
[Structures and the molecule editor](#structures-and-the-molecule-editor). In the
reference library, `Delete`, `F2` and `Enter` delete, rename and open the selected entries.

---

## File formats

| Format | Read | Write | Note |
|--------|:----:|:-----:|------|
| OMNIC `.spa` | yes | no | Thermo Fisher OMNIC spectra; metadata are read from the file header |
| JCAMP-DX `.jdx`, `.dx` | yes | no | for example the spectra of the NIST WebBook |
| `.irproj` | yes | yes | the project format of this program (JSON) |
| `.pdf` | no | yes | report |
| `.csv` | no | yes | peaks, spectrum or both |
| `.xlsx` | no | yes | peaks, spectrum and metadata |
| `.png`, `.svg` | no | yes | the spectrum as an image |
| `.mol` | yes | yes | structures in the molecule editor |
| `.sdf`, `.sd` | yes | no | structures in the molecule editor |

---

## Limits and things to know

- The suggestions of the program (assigned vibrations, ranked groups, the summary, library
  matches) are an aid for the person who evaluates the spectrum, not a replacement for
  that person's judgement.
- The functional group model was trained on condensed-phase and solution spectra, and its
  thresholds were set on the condensed-phase ones. Gas-phase spectra were left out, so the
  ranking is not meant for them.
- The `.spa` reader has been used with spectra from Nicolet iS5, iS10 and iS50
  instruments. If a file from another instrument cannot be read, open an issue and attach
  the file.
- The Windows installer and the macOS application are not signed, which is why the
  warnings described in the installation section appear.
- Automatic builds exist for Windows and for macOS with Apple Silicon only.
- Peak detection and baseline correction work on the spectrum as it is. They do not remove
  atmospheric CO₂ or water vapour; that is what the background measurement on the
  instrument is for.

---

## Troubleshooting

**"DLL load failed" for PySide6 on Windows.** Install the
[Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) and
start the program again.

**A `.spa` file cannot be read ("unknown magic").** The file is probably not a standard
OMNIC spectrum. Open an issue and attach the file.

**Peaks come out upside down, or none are found in a transmittance spectrum.** The program
decides between dips and maxima from the intensity unit stored in the file. If the file
declares the wrong unit, save the spectrum again with the right one.

**The program does not start on Linux.** Run it from a terminal to see the message of Qt.
Missing system libraries are listed in the installation section.

**A setting or the library seems damaged.** Close the program, rename the
`.ir-spectra-analyzer` folder in your home directory and start again. Your projects are not
affected. If you report a problem, say which version you use (*Help → About*) and what you
did just before it happened.

---

## For developers

### Layout of the source

```
ir-spectra-analyzer/
├── main.py                 # entry point
├── app/                    # application lifecycle, configuration, library and batch services
├── core/                   # domain models: spectrum, peak, project, undo commands
├── file_io/                # format registry, SPA and JCAMP readers, exporters
├── processing/             # signal processing, functional groups, consensus analysis
├── matching/               # reference database, similarity search, quality scoring
├── chemistry/              # RDKit adapters, molecule editor model, structure perception
├── reporting/              # PDF report builder and spectrum renderer
├── ui/                     # PySide6 interface: main window, panels, dialogs, widgets
├── storage/                # SQLite database, settings, built-in vibration library, group model
├── tools/                  # benchmark and training scripts for the functional group model
├── scripts/                # helper scripts (icon generator)
├── packaging/              # PyInstaller specifications and the Inno Setup script
├── assets/                 # application icon
├── docs/screenshots/       # pictures used in this file
├── tests/                  # test suite
└── IR_Spectral_Software_Architecture.md   # design notes
```

A few rules that the code follows:

1. The `ui/` layer does no file handling and no numerics; it calls the other layers.
2. `processing/` contains pure functions: arrays in, arrays out, no state.
3. `core.project.Project` is the single source of truth for the open workspace.
4. New file formats are added by registering a reader or a writer in
   `file_io.format_registry`, without changes elsewhere.

`IR_Spectral_Software_Architecture.md` explains the reasoning in more detail.

### Tests and checks

```bash
pip install -e ".[dev]"             # test and development tools

pytest -q                           # the whole test suite, runs without a display
ruff check . && ruff format --check .
mypy .                              # or: pre-commit run --all-files
```

The suite has about 1,800 tests (pytest and pytest-qt). They set `QT_QPA_PLATFORM=offscreen`
themselves, so no display is needed, and `tests/fixtures/` contains real OMNIC spectra for
the end-to-end tests.

### Contributing

Fork the repository, make a branch from `main`, add a test for the behaviour you change, run
ruff, mypy and pytest, and open a pull request. Commit messages are preferably written in
the conventional style (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

### Building the installers

The installers are built by the workflow
[`.github/workflows/release.yml`](.github/workflows/release.yml). It first runs the static
checks and the tests, then builds the Windows installer and the macOS disk image, and attaches
both to a GitHub Release. There are two ways to start it:

- push a tag of the form `v<version>`, for example `git tag v1.2.3 && git push origin v1.2.3`
  (use the version from `pyproject.toml`);
- or start the workflow by hand (*Actions → Build release installers → Run workflow* on
  `main`) and tick **publish**. It builds the version from `pyproject.toml` and creates the
  tag and the release on that commit.

The version number is kept in `pyproject.toml`, `app/config.py` and `packaging/installer.iss`.
`tests/test_security_packaging.py` compares the first two with the number it expects, so
change it there as well when you raise the version.

To build on your own machine:

```bash
# macOS
pip install -e ".[dev]" dmgbuild
python scripts/build_icon.py
IR_SPECTRA_VERSION=<version> pyinstaller packaging/ir-spectra-analyzer-mac.spec --clean --noconfirm
dmgbuild -s packaging/dmg_settings.py -D version=<version> -D arch=arm64 \
  "IR Spectra Analyzer" "dist/IR-Spectra-Analyzer-<version>-arm64.dmg"
```

```powershell
# Windows (the installer needs Inno Setup 6 from https://jrsoftware.org/)
pip install -e ".[dev]"
python scripts/build_icon.py
pyinstaller packaging\ir-spectra-analyzer.spec --clean --noconfirm
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging\installer.iss
```

The Windows installer ends up in `dist\installer\`.

---

## License and acknowledgements

The program is released under the MIT license, see [LICENSE](LICENSE). It may be used freely,
also commercially.

OMNIC is a registered trademark of Thermo Fisher Scientific. This project reads the `.spa`
file format but has no connection to the company. The program builds on RDKit, PyQtGraph,
PySide6, SciPy, Matplotlib, ReportLab, openpyxl and SpectroChemPy, and the reference data
of the NIST Chemistry WebBook were used for the functional group model and for the checks
of the vibration library. Thanks to the people who maintain them.
