"""Tests for batch PDF export from saved project files and overwrite handling."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from app.batch_project_pdf_export import (  # noqa: E402
    BatchProjectPDFExporter,
    BatchProjectPDFResult,
    BatchProjectPDFStatus,
    BatchProjectPDFSummary,
)
from app.output_path_policy import resolve_output_path  # noqa: E402
from core.peak import Peak  # noqa: E402
from core.project import Project  # noqa: E402
from core.spectrum import SpectralUnit, Spectrum  # noqa: E402
from reporting.pdf_generator import ReportOptions  # noqa: E402
from storage.project_serializer import ProjectSerializer  # noqa: E402
from ui.dialogs.batch_project_pdf_export_dialog import BatchProjectPDFExportDialog  # noqa: E402
from ui.workers.batch_project_pdf_export_worker import BatchProjectPDFExportWorker  # noqa: E402


def _make_project(path: Path, *, with_peak: bool = True) -> Project:
    """Create a synthetic Project for saved-project export tests."""
    wavenumbers = np.linspace(400.0, 4000.0, 64)
    intensities = np.linspace(0.1, 0.9, 64)
    spectrum = Spectrum(
        wavenumbers=wavenumbers,
        intensities=intensities,
        title=path.stem,
        source_path=path.with_suffix(".spa"),
        y_unit=SpectralUnit.ABSORBANCE,
    )
    project = Project(name=path.stem, spectrum=spectrum)
    if with_peak:
        project.peaks.append(
            Peak(position=1715.0, intensity=0.7, label="Edited Peak", vibration_id=42)
        )
    return project


def _write_project(path: Path, *, with_peak: bool = True) -> None:
    """Persist a synthetic project using the normal serializer."""
    ProjectSerializer().save(_make_project(path, with_peak=with_peak), path)


def test_resolve_output_path_modes(tmp_path):
    """Output-path helper should handle skip, overwrite, and rename explicitly."""
    target = tmp_path / "sample.pdf"
    target.write_bytes(b"old")
    (tmp_path / "sample (1).pdf").write_bytes(b"old-1")

    assert resolve_output_path(target, "skip") == ("skip", None)
    assert resolve_output_path(target, "overwrite") == ("write", target)
    assert resolve_output_path(target, "rename") == ("write", tmp_path / "sample (2).pdf")


def test_batch_project_pdf_exporter_empty_folder(tmp_path):
    """An empty input folder should produce an empty summary without failure."""
    exporter = BatchProjectPDFExporter()
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()

    summary = exporter.export_folder(input_folder, output_folder)

    assert summary.total_found == 0
    assert summary.exported == 0
    assert summary.skipped == 0
    assert summary.failed == 0
    assert output_folder.exists()


def test_batch_project_pdf_exporter_exports_one_project(tmp_path, monkeypatch):
    """A valid `.irproj` file should generate one exported PDF result."""
    exporter = BatchProjectPDFExporter()
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()
    project_file = input_folder / "edited.irproj"
    _write_project(project_file, with_peak=True)

    captured: dict[str, object] = {}

    def _fake_export(
        project: Project,
        output_path: Path,
        *,
        report_options: ReportOptions | None = None,
    ) -> None:
        captured["peak_labels"] = [peak.label for peak in project.peaks]
        output_path.write_bytes(b"%PDF-FAKE")

    monkeypatch.setattr(exporter, "_export_project", _fake_export)

    summary = exporter.export_folder(input_folder, output_folder)

    assert summary.total_found == 1
    assert summary.exported == 1
    assert summary.failed == 0
    result = summary.results[0]
    assert result.status == BatchProjectPDFStatus.EXPORTED
    assert result.output_path == output_folder / "edited.pdf"
    assert result.output_path.exists()
    assert captured["peak_labels"] == ["Edited Peak"]


def test_batch_project_pdf_exporter_continues_after_one_failure(tmp_path, monkeypatch):
    """A failed project file should not stop later files from exporting."""
    exporter = BatchProjectPDFExporter()
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()
    good_file = input_folder / "good.irproj"
    bad_file = input_folder / "bad.irproj"
    _write_project(good_file, with_peak=False)
    bad_file.write_text("{not json", encoding="utf-8")

    def _fake_export(
        project: Project,
        output_path: Path,
        *,
        report_options: ReportOptions | None = None,
    ) -> None:
        output_path.write_bytes(b"%PDF-FAKE")

    monkeypatch.setattr(exporter, "_export_project", _fake_export)

    summary = exporter.export_folder(input_folder, output_folder)

    assert summary.total_found == 2
    assert summary.exported == 1
    assert summary.failed == 1
    assert any(
        result.path.name == "good.irproj"
        and result.status == BatchProjectPDFStatus.EXPORTED
        and result.output_path == output_folder / "good.pdf"
        for result in summary.results
    )
    assert any(
        result.path.name == "bad.irproj" and result.status == BatchProjectPDFStatus.FAILED
        for result in summary.results
    )


def test_batch_project_pdf_exporter_skip_mode_skips_existing_output(tmp_path, monkeypatch):
    """overwrite_mode='skip' should skip an existing target file."""
    exporter = BatchProjectPDFExporter()
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()
    output_folder.mkdir()
    project_file = input_folder / "edited.irproj"
    _write_project(project_file)
    existing_pdf = output_folder / "edited.pdf"
    existing_pdf.write_bytes(b"old")

    def _should_not_export(
        project: Project,
        output_path: Path,
        *,
        report_options: ReportOptions | None = None,
    ) -> None:
        raise AssertionError("Export should be skipped when output already exists")

    monkeypatch.setattr(exporter, "_export_project", _should_not_export)

    summary = exporter.export_folder(input_folder, output_folder, overwrite_mode="skip")

    assert summary.exported == 0
    assert summary.skipped == 1
    assert summary.failed == 0
    assert summary.results[0].status == BatchProjectPDFStatus.SKIPPED
    assert summary.results[0].output_path == existing_pdf
    assert summary.results[0].reason == "output file already exists"


def test_batch_project_pdf_exporter_overwrite_mode_replaces_existing_output(tmp_path, monkeypatch):
    """overwrite_mode='overwrite' should replace an existing target file."""
    exporter = BatchProjectPDFExporter()
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()
    output_folder.mkdir()
    project_file = input_folder / "edited.irproj"
    _write_project(project_file)
    existing_pdf = output_folder / "edited.pdf"
    existing_pdf.write_bytes(b"old")

    def _fake_export(
        project: Project,
        output_path: Path,
        *,
        report_options: ReportOptions | None = None,
    ) -> None:
        output_path.write_bytes(b"new")

    monkeypatch.setattr(exporter, "_export_project", _fake_export)

    summary = exporter.export_folder(input_folder, output_folder, overwrite_mode="overwrite")

    assert summary.exported == 1
    assert summary.results[0].output_path == existing_pdf
    assert existing_pdf.read_bytes() == b"new"


def test_batch_project_pdf_exporter_rename_mode_generates_unique_output(tmp_path, monkeypatch):
    """overwrite_mode='rename' should write to the next available numbered filename."""
    exporter = BatchProjectPDFExporter()
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()
    output_folder.mkdir()
    project_file = input_folder / "edited.irproj"
    _write_project(project_file)
    (output_folder / "edited.pdf").write_bytes(b"old")
    (output_folder / "edited (1).pdf").write_bytes(b"old-1")

    def _fake_export(
        project: Project,
        output_path: Path,
        *,
        report_options: ReportOptions | None = None,
    ) -> None:
        output_path.write_bytes(b"%PDF-FAKE")

    monkeypatch.setattr(exporter, "_export_project", _fake_export)

    summary = exporter.export_folder(input_folder, output_folder, overwrite_mode="rename")

    assert summary.exported == 1
    assert summary.results[0].output_path == output_folder / "edited (2).pdf"
    assert summary.results[0].output_path.exists()


def test_batch_project_pdf_exporter_passes_report_options(tmp_path):
    """Exporter should forward report options into the existing report-builder path."""

    class _FakeReportBuilder:
        def __init__(self) -> None:
            self.received_options: ReportOptions | None = None

        def build(self, project: Project, output_path: Path) -> None:
            raise AssertionError("build() should not be used when report options are provided")

        def build_with_options(
            self, project: Project, output_path: Path, options: ReportOptions
        ) -> None:
            self.received_options = options
            output_path.write_bytes(b"%PDF-FAKE")

    report_builder = _FakeReportBuilder()
    exporter = BatchProjectPDFExporter(report_builder=report_builder)
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"
    input_folder.mkdir()
    project_file = input_folder / "edited.irproj"
    _write_project(project_file)
    options = ReportOptions(
        include_structures=False,
        include_peak_table=False,
        include_metadata=False,
    )

    summary = exporter.export_folder(input_folder, output_folder, report_options=options)

    assert summary.exported == 1
    assert report_builder.received_options == options


def test_batch_project_pdf_export_dialog_handles_missing_folders_safely(qtbot):
    """The dialog should show friendly messages when required folders are missing."""
    dlg = BatchProjectPDFExportDialog()
    qtbot.addWidget(dlg)

    dlg._on_export()
    assert dlg._summary_label.text() == "Choose project files or a folder first."

    dlg._input_folder_edit.setText("/tmp/input")
    dlg._on_export()
    assert dlg._summary_label.text() == "No output folder selected."


def test_batch_project_pdf_export_dialog_renders_summary_results(qtbot, tmp_path):
    """The dialog should render batch export counts and per-file result rows."""
    summary = BatchProjectPDFSummary(
        input_folder=tmp_path / "input",
        output_folder=tmp_path / "output",
        results=(
            BatchProjectPDFResult(
                path=tmp_path / "ok.irproj",
                status=BatchProjectPDFStatus.EXPORTED,
                output_path=tmp_path / "output" / "ok.pdf",
            ),
            BatchProjectPDFResult(
                path=tmp_path / "skip.irproj",
                status=BatchProjectPDFStatus.SKIPPED,
                reason="output file already exists",
                output_path=tmp_path / "output" / "skip.pdf",
            ),
            BatchProjectPDFResult(
                path=tmp_path / "bad.irproj",
                status=BatchProjectPDFStatus.FAILED,
                reason="Parse failure",
            ),
        ),
    )

    class _FakeExporter:
        def export_folder(
            self, input_folder, output_folder, *, report_options, overwrite_mode
        ) -> BatchProjectPDFSummary:
            return summary

        def scan_folder(self, folder: Path) -> list[Path]:
            return []

    dlg = BatchProjectPDFExportDialog(exporter=_FakeExporter())
    qtbot.addWidget(dlg)
    dlg._input_folder_edit.setText(str(tmp_path / "input"))
    dlg._output_folder_edit.setText(str(tmp_path / "output"))

    dlg._on_export()

    assert dlg._results_table.rowCount() == 3
    assert dlg._results_table.item(0, 0).text() == "ok.irproj"
    assert dlg._results_table.item(1, 1).text() == "skipped"
    assert dlg._results_table.item(2, 2).text() == "Parse failure"
    assert dlg._results_table.item(0, 3).text().endswith("ok.pdf")
    assert "Projects processed: 3" in dlg._summary_label.text()
    assert "Exported: 1 | Skipped: 1 | Failed: 1" in dlg._summary_label.text()


def test_batch_project_pdf_export_dialog_passes_overwrite_option(qtbot, tmp_path):
    """The dialog should pass overwrite mode and report options into the exporter."""

    class _FakeExporter:
        def __init__(self) -> None:
            self.received: tuple[str, str, ReportOptions, str] | None = None

        def export_folder(
            self, input_folder, output_folder, *, report_options, overwrite_mode
        ) -> BatchProjectPDFSummary:
            self.received = (input_folder, output_folder, report_options, overwrite_mode)
            return BatchProjectPDFSummary(
                input_folder=Path(input_folder),
                output_folder=Path(output_folder),
                results=(),
            )

        def scan_folder(self, folder: Path) -> list[Path]:
            return []

    exporter = _FakeExporter()
    dlg = BatchProjectPDFExportDialog(exporter=exporter)
    qtbot.addWidget(dlg)
    dlg._input_folder_edit.setText(str(tmp_path / "input"))
    dlg._output_folder_edit.setText(str(tmp_path / "output"))
    dlg._include_metadata_checkbox.setChecked(False)
    dlg._include_peak_table_checkbox.setChecked(False)
    dlg._include_structures_checkbox.setChecked(True)
    dlg._overwrite_mode_combo.setCurrentIndex(2)

    dlg._on_export()

    assert exporter.received is not None
    input_folder, output_folder, report_options, overwrite_mode = exporter.received
    assert input_folder == str(tmp_path / "input")
    assert output_folder == str(tmp_path / "output")
    assert report_options == ReportOptions(
        include_structures=True,
        include_peak_table=False,
        include_metadata=False,
    )
    assert overwrite_mode == "rename"


def test_batch_project_pdf_export_worker_emits_summary(monkeypatch, tmp_path):
    """Worker should emit the completed summary from the batch project-PDF exporter."""
    summary = BatchProjectPDFSummary(
        input_folder=tmp_path / "input",
        output_folder=tmp_path / "output",
        results=(),
    )
    captured = {}

    def _fake_export_folder(
        self,
        input_folder,
        output_folder,
        *,
        report_options,
        overwrite_mode,
    ):
        captured["args"] = (
            input_folder,
            output_folder,
            report_options,
            overwrite_mode,
        )
        return summary

    monkeypatch.setattr(BatchProjectPDFExporter, "export_folder", _fake_export_folder)
    options = ReportOptions(
        include_structures=True, include_peak_table=False, include_metadata=True
    )
    worker = BatchProjectPDFExportWorker(
        input_folder=tmp_path / "input",
        output_folder=tmp_path / "output",
        report_options=options,
        overwrite_mode="overwrite",
    )

    completed = []
    failures = []
    worker.completed.connect(completed.append)
    worker.failed.connect(failures.append)

    worker.run()

    assert failures == []
    assert completed == [summary]
    assert captured["args"] == (
        tmp_path / "input",
        tmp_path / "output",
        options,
        "overwrite",
    )


def test_batch_project_pdf_export_dialog_runs_background_export_for_default_exporter(
    qtbot,
    monkeypatch,
    tmp_path,
):
    """Default exporter path should run on a worker thread and update the dialog."""
    summary = BatchProjectPDFSummary(
        input_folder=tmp_path / "input",
        output_folder=tmp_path / "output",
        results=(
            BatchProjectPDFResult(
                path=tmp_path / "input" / "sample.irproj",
                status=BatchProjectPDFStatus.EXPORTED,
                output_path=tmp_path / "output" / "sample.pdf",
            ),
        ),
    )

    def _fake_export_folder(
        self,
        input_folder,
        output_folder,
        *,
        report_options,
        overwrite_mode,
    ):
        return summary

    monkeypatch.setattr(BatchProjectPDFExporter, "export_folder", _fake_export_folder)

    dlg = BatchProjectPDFExportDialog()
    qtbot.addWidget(dlg)
    dlg._input_folder_edit.setText(str(tmp_path / "input"))
    dlg._output_folder_edit.setText(str(tmp_path / "output"))
    dlg._update_export_button_state()

    dlg._on_export()

    qtbot.waitUntil(lambda: dlg._results_table.rowCount() == 1, timeout=10000)
    if dlg._export_thread is not None:
        qtbot.waitUntil(lambda: not dlg._export_thread.isRunning(), timeout=10000)

    assert dlg._results_table.item(0, 0).text() == "sample.irproj"
    assert "Exported: 1 | Skipped: 0 | Failed: 0" in dlg._summary_label.text()


# ---------------------------------------------------------------------------
# Exporting chosen project files only
# ---------------------------------------------------------------------------


def _fake_pdf(project: Project, output_path: Path, *, report_options=None) -> None:
    output_path.write_bytes(b"%PDF-FAKE " + project.name.encode())


def test_export_files_exports_only_the_chosen_projects(tmp_path, monkeypatch):
    folder = tmp_path / "input"
    folder.mkdir()
    for name in ("a", "b", "c"):
        _write_project(folder / f"{name}.irproj")
    exporter = BatchProjectPDFExporter()
    monkeypatch.setattr(exporter, "_export_project", _fake_pdf)
    seen: list[tuple[int, int, str]] = []

    summary = exporter.export_files(
        [folder / "c.irproj", folder / "a.irproj", folder / "c.irproj"],  # c twice
        tmp_path / "out",
        progress=lambda position, total, path: seen.append((position, total, path.name)),
    )

    assert [result.path.name for result in summary.results] == ["c.irproj", "a.irproj"]
    assert summary.exported == 2
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["a.pdf", "c.pdf"]
    assert seen == [(1, 2, "c.irproj"), (2, 2, "a.irproj")]
    assert summary.input_folder == folder


def test_export_files_reports_a_missing_file_and_goes_on(tmp_path, monkeypatch):
    _write_project(tmp_path / "ok.irproj")
    exporter = BatchProjectPDFExporter()
    monkeypatch.setattr(exporter, "_export_project", _fake_pdf)

    summary = exporter.export_files(
        [tmp_path / "gone.irproj", tmp_path / "ok.irproj"], tmp_path / "out"
    )

    assert [result.status for result in summary.results] == [
        BatchProjectPDFStatus.FAILED,
        BatchProjectPDFStatus.EXPORTED,
    ]
    assert summary.results[0].reason == "project file not found"


def test_projects_with_the_same_name_do_not_overwrite_each_other(tmp_path, monkeypatch):
    for folder in ("week1", "week2"):
        (tmp_path / folder).mkdir()
        _write_project(tmp_path / folder / "sample.irproj")
    exporter = BatchProjectPDFExporter()
    monkeypatch.setattr(exporter, "_export_project", _fake_pdf)

    summary = exporter.export_files(
        [tmp_path / "week1" / "sample.irproj", tmp_path / "week2" / "sample.irproj"],
        tmp_path / "out",
        overwrite_mode="overwrite",
    )

    assert summary.exported == 2
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == [
        "sample (1).pdf",
        "sample.pdf",
    ]
    assert summary.input_folder == tmp_path


def test_worker_exports_chosen_files_and_reports_progress(tmp_path, monkeypatch):
    for name in ("a", "b"):
        _write_project(tmp_path / f"{name}.irproj")
    monkeypatch.setattr(BatchProjectPDFExporter, "_export_project", staticmethod(_fake_pdf))
    worker = BatchProjectPDFExportWorker(
        output_folder=tmp_path / "out",
        files=[tmp_path / "b.irproj"],
        report_options=ReportOptions(),
        overwrite_mode="skip",
    )
    completed: list[BatchProjectPDFSummary] = []
    progress: list[tuple[int, int, str]] = []
    worker.completed.connect(completed.append)
    worker.progress.connect(lambda position, total, path: progress.append((position, total, path)))

    worker.run()

    assert [result.path.name for result in completed[0].results] == ["b.irproj"]
    assert progress == [(1, 1, str(tmp_path / "b.irproj"))]


class _RecordingExporter:
    """Stands in for the exporter; lists real folders and records what is exported."""

    def __init__(self) -> None:
        self.files: list[Path] | None = None

    def scan_folder(self, folder: Path) -> list[Path]:
        return BatchProjectPDFExporter().scan_folder(folder)

    def export_files(self, files, output_folder, *, report_options, overwrite_mode):
        self.files = list(files)
        return BatchProjectPDFSummary(
            input_folder=Path(files[0]).parent,
            output_folder=Path(output_folder),
            results=tuple(
                BatchProjectPDFResult(
                    path=Path(path),
                    status=BatchProjectPDFStatus.EXPORTED,
                    output_path=Path(output_folder) / f"{Path(path).stem}.pdf",
                )
                for path in files
            ),
        )

    def export_folder(self, *args, **kwargs):  # pragma: no cover - must not be used
        raise AssertionError("a listed selection exports the ticked files only")


def _project_folder(tmp_path: Path, names=("A-01", "A-02", "B-01", "B-02")) -> Path:
    folder = tmp_path / "projects"
    folder.mkdir()
    for name in names:
        _write_project(folder / f"{name}.irproj")
    (folder / "notes.txt").write_text("not a project", encoding="utf-8")
    return folder


def _ticked(dlg: BatchProjectPDFExportDialog) -> list[str]:
    return [path.name for path in dlg._checked_files()]


def test_dialog_lists_a_folder_with_every_project_ticked(qtbot, tmp_path):
    folder = _project_folder(tmp_path)
    dlg = BatchProjectPDFExportDialog(exporter=_RecordingExporter())
    qtbot.addWidget(dlg)

    dlg._set_input_folder(folder)

    assert dlg._results_table.rowCount() == 4
    assert _ticked(dlg) == ["A-01.irproj", "A-02.irproj", "B-01.irproj", "B-02.irproj"]
    assert dlg._selection_label.text() == "4 of 4 selected"
    assert not dlg._export_button.isEnabled()  # no output folder yet
    dlg._set_output_folder(tmp_path / "out")
    assert dlg._export_button.isEnabled()


def test_dialog_ticks_only_the_picked_files_and_exports_them(qtbot, tmp_path, monkeypatch):
    from ui.dialogs import batch_project_pdf_export_dialog as module

    folder = _project_folder(tmp_path)
    picked = [str(folder / "A-02.irproj"), str(folder / "B-01.irproj")]
    monkeypatch.setattr(
        module.QFileDialog, "getOpenFileNames", lambda *args, **kwargs: (picked, "")
    )
    exporter = _RecordingExporter()
    dlg = BatchProjectPDFExportDialog(exporter=exporter)
    qtbot.addWidget(dlg)

    dlg._on_choose_files()
    dlg._set_output_folder(tmp_path / "out")

    assert dlg._input_folder_edit.text() == str(folder)
    assert dlg._results_table.rowCount() == 4  # the whole folder is listed
    assert _ticked(dlg) == ["A-02.irproj", "B-01.irproj"]
    assert dlg._selection_label.text() == "2 of 4 selected"

    dlg._on_export()

    assert [path.name for path in exporter.files or []] == ["A-02.irproj", "B-01.irproj"]
    statuses = {
        dlg._results_table.item(row, 0).text(): dlg._results_table.item(row, 1).text()
        for row in range(dlg._results_table.rowCount())
    }
    assert statuses == {
        "A-01.irproj": "",
        "A-02.irproj": "exported",
        "B-01.irproj": "exported",
        "B-02.irproj": "",
    }
    assert "Exported: 2 | Skipped: 0 | Failed: 0" in dlg._summary_label.text()


def test_dialog_filter_select_none_and_space_toggle(qtbot, tmp_path):
    from PySide6.QtCore import QItemSelectionModel, Qt

    folder = _project_folder(tmp_path)
    dlg = BatchProjectPDFExportDialog(exporter=_RecordingExporter())
    qtbot.addWidget(dlg)
    dlg._set_input_folder(folder)
    dlg._set_output_folder(tmp_path / "out")

    dlg._filter_edit.setText("a-")  # case-insensitive
    assert [dlg._results_table.isRowHidden(row) for row in range(4)] == [
        False,
        False,
        True,
        True,
    ]
    dlg._select_none_button.click()  # only the visible rows
    assert _ticked(dlg) == ["B-01.irproj", "B-02.irproj"]

    dlg._filter_edit.clear()
    dlg._select_none_button.click()
    assert _ticked(dlg) == []
    assert not dlg._export_button.isEnabled()
    dlg._on_export()
    assert dlg._summary_label.text() == "No project is ticked."

    # Highlight rows 1-3 and press Space: all three get ticked at once.
    table = dlg._results_table
    table.setFocus()
    selection = table.selectionModel()
    for row in (1, 2, 3):
        selection.select(
            table.model().index(row, 0),
            QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows,
        )
    qtbot.keyClick(table, Qt.Key.Key_Space)
    assert _ticked(dlg) == ["A-02.irproj", "B-01.irproj", "B-02.irproj"]
    assert dlg._export_button.isEnabled()
    qtbot.keyClick(table, Qt.Key.Key_Space)
    assert _ticked(dlg) == []


def test_dialog_exports_real_pdfs_for_the_ticked_projects(qtbot, tmp_path):
    """End to end: real projects, the real exporter on its worker thread, real PDFs."""
    folder = _project_folder(tmp_path, names=("one", "two", "three"))
    dlg = BatchProjectPDFExportDialog()
    qtbot.addWidget(dlg)
    dlg._set_input_files([folder / "one.irproj", folder / "three.irproj"])
    dlg._set_output_folder(tmp_path / "pdf")

    dlg._on_export()
    qtbot.waitUntil(lambda: dlg._export_thread is None, timeout=60000)

    pdfs = sorted((tmp_path / "pdf").glob("*.pdf"))
    assert [pdf.name for pdf in pdfs] == ["one.pdf", "three.pdf"]
    assert all(pdf.read_bytes().startswith(b"%PDF") for pdf in pdfs)
    assert "Exported: 2 | Skipped: 0 | Failed: 0" in dlg._summary_label.text()
    assert dlg._export_button.isEnabled()
