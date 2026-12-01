"""Application-layer batch PDF export for saved project files."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from app.output_path_policy import resolve_output_path
from core.project import Project
from reporting.pdf_generator import ReportOptions
from reporting.report_builder import ReportBuilder
from storage.project_serializer import ProjectSerializer

#: Called before each project is exported: (position from 1, total, project file).
ProgressCallback = Callable[[int, int, Path], None]

REASON_OUTPUT_EXISTS = "output file already exists"
REASON_NOT_FOUND = "project file not found"


def _path_key(path: Path) -> str:
    """Comparable form of a path (absolute, case-folded where the OS ignores case)."""
    return os.path.normcase(os.path.abspath(path))


class BatchProjectPDFStatus(StrEnum):
    """Outcome of processing a single file during batch project PDF export."""

    EXPORTED = "exported"
    SKIPPED = "skipped"
    FAILED = "failed"


@dataclass(frozen=True)
class BatchProjectPDFResult:
    """Result of attempting to export one project file to PDF."""

    path: Path
    status: BatchProjectPDFStatus
    reason: str = ""
    output_path: Path | None = None


@dataclass(frozen=True)
class BatchProjectPDFSummary:
    """Structured summary for a completed batch project PDF export run."""

    input_folder: Path
    output_folder: Path
    results: tuple[BatchProjectPDFResult, ...]

    @property
    def total_found(self) -> int:
        """Number of `.irproj` files processed (found in the folder, or chosen)."""
        return len(self.results)

    @property
    def exported(self) -> int:
        """Count of successfully exported project PDFs."""
        return sum(result.status == BatchProjectPDFStatus.EXPORTED for result in self.results)

    @property
    def skipped(self) -> int:
        """Count of skipped project PDF exports."""
        return sum(result.status == BatchProjectPDFStatus.SKIPPED for result in self.results)

    @property
    def failed(self) -> int:
        """Count of failed project PDF exports."""
        return sum(result.status == BatchProjectPDFStatus.FAILED for result in self.results)


class BatchProjectPDFExporter:
    """Service for exporting PDF reports from saved `.irproj` files."""

    def __init__(
        self,
        serializer: ProjectSerializer | None = None,
        report_builder: ReportBuilder | None = None,
    ) -> None:
        self._serializer = serializer or ProjectSerializer()
        self._report_builder = report_builder or ReportBuilder()

    def export_folder(
        self,
        input_folder: str | Path,
        output_folder: str | Path,
        *,
        report_options: ReportOptions | None = None,
        overwrite_mode: str = "skip",
        progress: ProgressCallback | None = None,
    ) -> BatchProjectPDFSummary:
        """Export PDF reports for all `.irproj` files in the input folder."""
        input_path = Path(input_folder)
        files = self.scan_folder(input_path)
        return self._export_paths(
            files,
            input_path,
            Path(output_folder),
            report_options=report_options,
            overwrite_mode=overwrite_mode,
            progress=progress,
        )

    def export_files(
        self,
        files: Iterable[str | Path],
        output_folder: str | Path,
        *,
        report_options: ReportOptions | None = None,
        overwrite_mode: str = "skip",
        progress: ProgressCallback | None = None,
    ) -> BatchProjectPDFSummary:
        """Export PDF reports for the chosen project files only.

        The files are exported in the given order; a file listed twice is
        exported once, and a missing file is reported as failed without
        stopping the others.
        """
        chosen: list[Path] = []
        seen: set[str] = set()
        for entry in files:
            path = Path(entry)
            key = _path_key(path)
            if key not in seen:
                seen.add(key)
                chosen.append(path)
        return self._export_paths(
            chosen,
            self._common_folder(chosen),
            Path(output_folder),
            report_options=report_options,
            overwrite_mode=overwrite_mode,
            progress=progress,
        )

    def _export_paths(
        self,
        files: list[Path],
        input_folder: Path,
        output_folder: Path,
        *,
        report_options: ReportOptions | None,
        overwrite_mode: str,
        progress: ProgressCallback | None,
    ) -> BatchProjectPDFSummary:
        """Export each project of *files* to a PDF in *output_folder*."""
        self._ensure_output_folder(output_folder)

        results: list[BatchProjectPDFResult] = []
        # PDFs written by this run: two projects with the same name (chosen
        # from different folders) must not overwrite or skip each other.
        written: set[str] = set()
        for position, file_path in enumerate(files, start=1):
            if progress is not None:
                progress(position, len(files), file_path)
            if not file_path.is_file():
                results.append(
                    BatchProjectPDFResult(
                        path=file_path,
                        status=BatchProjectPDFStatus.FAILED,
                        reason=REASON_NOT_FOUND,
                    )
                )
                continue

            pdf_path = self._output_path_for(file_path, output_folder)
            mode = "rename" if _path_key(pdf_path) in written else overwrite_mode
            action, resolved_path = resolve_output_path(pdf_path, mode)
            if action == "skip":
                results.append(
                    BatchProjectPDFResult(
                        path=file_path,
                        status=BatchProjectPDFStatus.SKIPPED,
                        reason=REASON_OUTPUT_EXISTS,
                        output_path=pdf_path,
                    )
                )
                continue

            if resolved_path is None:
                raise AssertionError("resolve_output_path returned no destination for write action")

            try:
                project = self._load_project(file_path)
                self._export_project(project, resolved_path, report_options=report_options)
            except Exception as exc:  # noqa: BLE001
                results.append(
                    BatchProjectPDFResult(
                        path=file_path,
                        status=BatchProjectPDFStatus.FAILED,
                        reason=self._format_error(exc),
                        output_path=resolved_path,
                    )
                )
                continue

            written.add(_path_key(resolved_path))
            results.append(
                BatchProjectPDFResult(
                    path=file_path,
                    status=BatchProjectPDFStatus.EXPORTED,
                    output_path=resolved_path,
                )
            )

        return BatchProjectPDFSummary(
            input_folder=input_folder,
            output_folder=output_folder,
            results=tuple(results),
        )

    @staticmethod
    def _common_folder(files: list[Path]) -> Path:
        """The folder the chosen files share (their nearest common parent)."""
        if not files:
            return Path()
        parents = [str(path.absolute().parent) for path in files]
        try:
            return Path(os.path.commonpath(parents))
        except ValueError:  # different drives on Windows
            return Path(parents[0])

    def scan_folder(self, folder: Path) -> list[Path]:
        """Return non-recursive `.irproj` files from a folder, sorted by filename."""
        if not folder.exists():
            raise FileNotFoundError(f"Input folder not found: {folder}")
        if not folder.is_dir():
            raise NotADirectoryError(f"Input folder is not a directory: {folder}")
        return sorted(
            path for path in folder.iterdir() if path.is_file() and path.suffix.lower() == ".irproj"
        )

    def _load_project(self, path: Path) -> Project:
        """Load a saved project using the normal serializer pipeline."""
        return self._serializer.load(path)

    def _export_project(
        self,
        project: Project,
        output_path: Path,
        *,
        report_options: ReportOptions | None = None,
    ) -> None:
        """Render and save a PDF report for a single loaded project."""
        if report_options is None:
            self._report_builder.build(project, output_path)
            return
        self._report_builder.build_with_options(project, output_path, report_options)

    @staticmethod
    def _output_path_for(source_path: Path, output_folder: Path) -> Path:
        """Return the PDF destination path for a given input project file."""
        return output_folder / f"{source_path.stem}.pdf"

    @staticmethod
    def _ensure_output_folder(folder: Path) -> None:
        """Create the output folder if needed and validate it is a directory."""
        if folder.exists() and not folder.is_dir():
            raise NotADirectoryError(f"Output folder is not a directory: {folder}")
        folder.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _format_error(exc: Exception) -> str:
        """Return a concise one-line error message for UI display."""
        message = str(exc).strip()
        if not message:
            return exc.__class__.__name__
        return message.splitlines()[0]
