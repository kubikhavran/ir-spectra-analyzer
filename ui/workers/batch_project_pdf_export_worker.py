"""Background worker for batch PDF export from saved projects."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot

from app.batch_project_pdf_export import BatchProjectPDFExporter
from reporting.pdf_generator import ReportOptions


class BatchProjectPDFExportWorker(QObject):
    """Run bulk project-PDF export on a worker thread.

    With *files* only those projects are exported; otherwise every project in
    *input_folder*.
    """

    completed = Signal(object)
    failed = Signal(str)
    finished = Signal()
    #: (position from 1, total, project file path) before each project.
    progress = Signal(int, int, str)

    def __init__(
        self,
        *,
        input_folder: str | Path | None = None,
        output_folder: str | Path,
        report_options: ReportOptions,
        overwrite_mode: str,
        files: Sequence[str | Path] | None = None,
    ) -> None:
        super().__init__()
        self._input_folder = input_folder
        self._output_folder = output_folder
        self._report_options = report_options
        self._overwrite_mode = overwrite_mode
        self._files = list(files) if files is not None else None

    def _emit_progress(self, position: int, total: int, path: Path) -> None:
        self.progress.emit(position, total, str(path))

    @Slot()
    def run(self) -> None:
        exporter = BatchProjectPDFExporter()
        try:
            if self._files is not None:
                summary = exporter.export_files(
                    self._files,
                    self._output_folder,
                    report_options=self._report_options,
                    overwrite_mode=self._overwrite_mode,
                    progress=self._emit_progress,
                )
            else:
                if self._input_folder is None:
                    raise ValueError("No input folder or project files to export")
                summary = exporter.export_folder(
                    self._input_folder,
                    self._output_folder,
                    report_options=self._report_options,
                    overwrite_mode=self._overwrite_mode,
                )
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))
        else:
            self.completed.emit(summary)
        finally:
            self.finished.emit()
