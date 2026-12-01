"""Dialog for bulk PDF export from saved `.irproj` files.

Projects are chosen either as a whole folder (every project in it is ticked)
or one by one in the system file dialog (only the picked ones are ticked).
The list always shows every project of that folder, so the selection can be
changed before exporting: tick boxes, a name filter, Select All / None, and
Space to tick or untick all highlighted rows. Only ticked projects are
exported.
"""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QEvent, QMetaObject, QObject, Qt, QThread
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.batch_project_pdf_export import BatchProjectPDFExporter, BatchProjectPDFSummary
from app.output_path_policy import OVERWRITE_MODE_OPTIONS
from app.report_presets import ReportPresetManager
from reporting.pdf_generator import ReportOptions
from ui.dialogs.background_task_dialog import BackgroundTaskDialogMixin
from ui.i18n import tr
from ui.report_options_widget import ReportOptionsWidget

#: Item data of the file cell: the project's full path.
_PATH_ROLE = Qt.ItemDataRole.UserRole
_STATUS_COLUMN = 1
_REASON_COLUMN = 2
_OUTPUT_COLUMN = 3


def _path_key(path: str | Path) -> str:
    return os.path.normcase(os.path.abspath(path))


class BatchProjectPDFExportDialog(BackgroundTaskDialogMixin, QDialog):
    """Dialog for exporting PDF reports from saved `.irproj` files."""

    def __init__(
        self,
        exporter: BatchProjectPDFExporter | None = None,
        parent=None,
        *,
        preset_manager: ReportPresetManager | None = None,
    ) -> None:
        super().__init__(parent)
        self._exporter = exporter or BatchProjectPDFExporter()
        self._preset_manager = preset_manager
        self._export_thread: QThread | None = None
        self._background_thread_attribute = "_export_thread"
        self._populating = False
        self.setWindowTitle("Batch Export Project PDFs")
        self.setMinimumSize(860, 600)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the dialog layout."""
        root_layout = QVBoxLayout(self)

        input_layout = QHBoxLayout()
        self._input_folder_edit = QLineEdit()
        self._input_folder_edit.setReadOnly(True)
        self._input_folder_edit.setPlaceholderText(
            "Choose project files or a folder with .irproj files"
        )
        self._choose_files_button = QPushButton("Choose Files...")
        self._choose_files_button.setToolTip(
            "Pick particular projects (Ctrl+click or Shift+click picks several)"
        )
        self._choose_files_button.clicked.connect(self._on_choose_files)
        self._browse_input_button = QPushButton("Choose Folder...")
        self._browse_input_button.setToolTip("List every project in a folder, all ticked")
        self._browse_input_button.clicked.connect(self._on_browse_input)
        input_layout.addWidget(QLabel("Projects:"))
        input_layout.addWidget(self._input_folder_edit)
        input_layout.addWidget(self._choose_files_button)
        input_layout.addWidget(self._browse_input_button)
        root_layout.addLayout(input_layout)

        output_layout = QHBoxLayout()
        self._output_folder_edit = QLineEdit()
        self._output_folder_edit.setReadOnly(True)
        self._output_folder_edit.setPlaceholderText("Choose a folder for exported PDFs")
        self._browse_output_button = QPushButton("Browse Output...")
        self._browse_output_button.clicked.connect(self._on_browse_output)
        output_layout.addWidget(QLabel("Output:"))
        output_layout.addWidget(self._output_folder_edit)
        output_layout.addWidget(self._browse_output_button)
        root_layout.addLayout(output_layout)

        overwrite_layout = QHBoxLayout()
        self._overwrite_mode_combo = QComboBox()
        for label, value in OVERWRITE_MODE_OPTIONS:
            self._overwrite_mode_combo.addItem(label, value)
        overwrite_layout.addWidget(QLabel("When output exists:"))
        overwrite_layout.addWidget(self._overwrite_mode_combo)
        overwrite_layout.addStretch()
        root_layout.addLayout(overwrite_layout)

        self._report_options_widget = ReportOptionsWidget(
            preset_manager=self._preset_manager,
            parent=self,
        )
        self._preset_combo = self._report_options_widget._preset_combo
        self._save_preset_button = self._report_options_widget._save_preset_button
        self._delete_preset_button = self._report_options_widget._delete_preset_button
        self._include_metadata_checkbox = self._report_options_widget._include_metadata_checkbox
        self._include_peak_table_checkbox = self._report_options_widget._include_peak_table_checkbox
        self._include_structures_checkbox = self._report_options_widget._include_structures_checkbox
        root_layout.addWidget(self._report_options_widget)

        self._summary_label = QLabel(
            "Choose project files or a folder, and an output folder, then click Export."
        )
        self._summary_label.setTextFormat(Qt.TextFormat.PlainText)
        self._summary_label.setWordWrap(True)
        root_layout.addWidget(self._summary_label)

        selection_layout = QHBoxLayout()
        self._filter_edit = QLineEdit()
        self._filter_edit.setPlaceholderText("Filter by name")
        self._filter_edit.setClearButtonEnabled(True)
        self._filter_edit.textChanged.connect(self._apply_filter)
        self._select_all_button = QPushButton("Select All")
        self._select_all_button.setToolTip(
            "Tick every listed project (only those the filter shows)"
        )
        self._select_all_button.clicked.connect(lambda: self._set_visible_checked(True))
        self._select_none_button = QPushButton("Select None")
        self._select_none_button.setToolTip(
            "Untick every listed project (only those the filter shows)"
        )
        self._select_none_button.clicked.connect(lambda: self._set_visible_checked(False))
        self._selection_label = QLabel("")
        selection_layout.addWidget(self._filter_edit, 1)
        selection_layout.addWidget(self._select_all_button)
        selection_layout.addWidget(self._select_none_button)
        selection_layout.addWidget(self._selection_label)
        root_layout.addLayout(selection_layout)

        self._results_table = QTableWidget(0, 4)
        self._results_table.setHorizontalHeaderLabels(["File", "Status", "Reason", "Output PDF"])
        self._results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._results_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._results_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._results_table.setToolTip(
            "Tick the projects to export; Space ticks or unticks the highlighted rows"
        )
        self._results_table.verticalHeader().setVisible(False)
        header = self._results_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(_STATUS_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(_REASON_COLUMN, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(_OUTPUT_COLUMN, QHeaderView.ResizeMode.ResizeToContents)
        self._results_table.itemChanged.connect(self._on_item_changed)
        self._results_table.installEventFilter(self)
        root_layout.addWidget(self._results_table, 1)

        buttons_layout = QHBoxLayout()
        self._export_button = QPushButton("Export")
        self._export_button.setEnabled(False)
        self._export_button.clicked.connect(self._on_export)
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self._export_button)
        buttons_layout.addWidget(close_button)
        root_layout.addLayout(buttons_layout)
        self._update_selection_state()

    # ------------------------------------------------------------------
    # Choosing projects
    # ------------------------------------------------------------------

    def _on_choose_files(self) -> None:
        """Pick particular project files; the folder's other projects are listed unticked."""
        files, _filter = QFileDialog.getOpenFileNames(
            self,
            tr("Select Project Files"),
            self._input_folder_edit.text().strip(),
            tr("IR projects (*.irproj)"),
        )
        if files:
            self._set_input_files([Path(path) for path in files])

    def _on_browse_input(self) -> None:
        """Open a folder picker for the saved-project folder."""
        folder = QFileDialog.getExistingDirectory(
            self, tr("Select Folder with Project Files"), self._input_folder_edit.text().strip()
        )
        if folder:
            self._set_input_folder(Path(folder))

    def _on_browse_output(self) -> None:
        """Open a folder picker for the PDF output folder."""
        folder = QFileDialog.getExistingDirectory(
            self,
            tr("Select Output Folder for PDF Reports"),
            self._output_folder_edit.text().strip() or self._input_folder_edit.text().strip(),
        )
        if folder:
            self._set_output_folder(Path(folder))

    def _scan(self, folder: Path) -> list[Path] | None:
        """The folder's projects, or ``None`` (with the reason shown) when it cannot be read."""
        try:
            return list(self._exporter.scan_folder(folder))
        except (FileNotFoundError, NotADirectoryError, PermissionError) as exc:
            self._summary_label.setText(str(exc))
            self._populate_file_list([])
            return None

    def _set_input_folder(self, folder: Path) -> None:
        """List every project of *folder*, all ticked."""
        self._input_folder_edit.setText(str(folder))
        files = self._scan(folder)
        if files is None:
            return
        self._populate_file_list(files)
        if files:
            self._summary_label.setText(
                tr("Found {count} project file(s) in the folder; all are ticked.").format(
                    count=len(files)
                )
            )
        else:
            self._summary_label.setText(tr("No .irproj files found in the selected folder."))

    def _set_input_files(self, files: list[Path]) -> None:
        """List the projects of the files' folder with only *files* ticked."""
        folder = files[0].parent
        self._input_folder_edit.setText(str(folder))
        listed = self._scan(folder) or []
        known = {_path_key(path) for path in listed}
        # A picked file the scan does not list (another folder, another
        # extension typed by hand) is still exported.
        extra = [path for path in files if _path_key(path) not in known]
        chosen = {_path_key(path) for path in files}
        self._populate_file_list([*listed, *extra], ticked=chosen)
        self._summary_label.setText(
            tr("{checked} of {count} project files are ticked.").format(
                checked=len(self._checked_files()), count=len(listed) + len(extra)
            )
        )

    def _set_output_folder(self, folder: Path) -> None:
        """Store the selected output folder."""
        self._output_folder_edit.setText(str(folder))
        self._clear_results()
        self._update_export_button_state()
        if self._listed_files() or self._input_folder_edit.text().strip():
            self._summary_label.setText(tr("Ready to export project PDFs."))

    # ------------------------------------------------------------------
    # The project list
    # ------------------------------------------------------------------

    def _populate_file_list(self, files: list[Path], *, ticked: set[str] | None = None) -> None:
        """Show *files* as rows with a tick box; all ticked unless *ticked* says otherwise."""
        self._populating = True
        try:
            self._results_table.setRowCount(0)
            for path in files:
                row = self._results_table.rowCount()
                self._results_table.insertRow(row)
                item = QTableWidgetItem(path.name)
                item.setFlags(
                    Qt.ItemFlag.ItemIsEnabled
                    | Qt.ItemFlag.ItemIsSelectable
                    | Qt.ItemFlag.ItemIsUserCheckable
                )
                is_ticked = ticked is None or _path_key(path) in ticked
                item.setCheckState(Qt.CheckState.Checked if is_ticked else Qt.CheckState.Unchecked)
                item.setData(_PATH_ROLE, str(path))
                item.setToolTip(str(path))
                self._results_table.setItem(row, 0, item)
                for column in (_STATUS_COLUMN, _REASON_COLUMN, _OUTPUT_COLUMN):
                    self._results_table.setItem(row, column, QTableWidgetItem(""))
        finally:
            self._populating = False
        self._apply_filter(self._filter_edit.text())
        self._update_selection_state()

    def _file_item(self, row: int) -> QTableWidgetItem | None:
        item = self._results_table.item(row, 0)
        if item is None or not item.data(_PATH_ROLE):
            return None
        return item

    def _listed_files(self) -> list[Path]:
        """Every project in the list, ticked or not."""
        items = (self._file_item(row) for row in range(self._results_table.rowCount()))
        return [Path(str(item.data(_PATH_ROLE))) for item in items if item is not None]

    def _checked_files(self) -> list[Path]:
        """The ticked projects, in list order."""
        files: list[Path] = []
        for row in range(self._results_table.rowCount()):
            item = self._file_item(row)
            if item is not None and item.checkState() == Qt.CheckState.Checked:
                files.append(Path(str(item.data(_PATH_ROLE))))
        return files

    def _apply_filter(self, text: str) -> None:
        """Hide the projects whose name does not contain *text*."""
        needle = text.strip().casefold()
        for row in range(self._results_table.rowCount()):
            item = self._results_table.item(row, 0)
            hidden = bool(needle) and item is not None and needle not in item.text().casefold()
            self._results_table.setRowHidden(row, hidden)

    def _set_visible_checked(self, checked: bool) -> None:
        """Tick or untick every project the filter shows."""
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        self._populating = True
        try:
            for row in range(self._results_table.rowCount()):
                item = self._file_item(row)
                if item is not None and not self._results_table.isRowHidden(row):
                    item.setCheckState(state)
        finally:
            self._populating = False
        self._update_selection_state()

    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        if not self._populating and item.column() == 0:
            self._update_selection_state()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 (Qt override)
        """Space ticks or unticks all highlighted rows at once."""
        if (
            watched is self._results_table
            and event.type() == QEvent.Type.KeyPress
            and isinstance(event, QKeyEvent)
            and event.key() == Qt.Key.Key_Space
        ):
            rows = sorted({index.row() for index in self._results_table.selectedIndexes()})
            items = [item for row in rows if (item := self._file_item(row)) is not None]
            if len(items) > 1:
                all_ticked = all(item.checkState() == Qt.CheckState.Checked for item in items)
                state = Qt.CheckState.Unchecked if all_ticked else Qt.CheckState.Checked
                self._populating = True
                try:
                    for item in items:
                        item.setCheckState(state)
                finally:
                    self._populating = False
                self._update_selection_state()
                return True
        return bool(super().eventFilter(watched, event))

    def _update_selection_state(self) -> None:
        """Show how many projects are ticked and enable Export accordingly."""
        listed = len(self._listed_files())
        has_list = listed > 0
        self._selection_label.setText(
            tr("{checked} of {total} selected").format(
                checked=len(self._checked_files()), total=listed
            )
            if has_list
            else ""
        )
        for widget in (self._filter_edit, self._select_all_button, self._select_none_button):
            widget.setEnabled(has_list and self._export_thread is None)
        self._update_export_button_state()

    def _update_export_button_state(self) -> None:
        """Enable Export once there is something to export and an output folder."""
        has_output = bool(self._output_folder_edit.text().strip())
        if self._listed_files():
            has_input = bool(self._checked_files())
        else:
            has_input = bool(self._input_folder_edit.text().strip())
        self._export_button.setEnabled(has_input and has_output and self._export_thread is None)

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def _on_export(self) -> None:
        """Export the ticked projects (or the whole folder when nothing is listed)."""
        input_text = self._input_folder_edit.text().strip()
        listed = self._listed_files()
        if not listed and not input_text:
            self._summary_label.setText(tr("Choose project files or a folder first."))
            return

        output_text = self._output_folder_edit.text().strip()
        if not output_text:
            self._summary_label.setText(tr("No output folder selected."))
            return

        files = self._checked_files() if listed else None
        if files is not None and not files:
            self._summary_label.setText(tr("No project is ticked."))
            return

        if self._export_thread is not None:
            return

        self._clear_results()
        report_options = self._current_report_options()
        overwrite_mode = str(self._overwrite_mode_combo.currentData())
        if isinstance(self._exporter, BatchProjectPDFExporter):
            self._start_background_export(
                input_text,
                output_text,
                files=files,
                report_options=report_options,
                overwrite_mode=overwrite_mode,
            )
            return

        try:
            if files is not None:
                summary = self._exporter.export_files(
                    files,
                    output_text,
                    report_options=report_options,
                    overwrite_mode=overwrite_mode,
                )
            else:
                summary = self._exporter.export_folder(
                    input_text,
                    output_text,
                    report_options=report_options,
                    overwrite_mode=overwrite_mode,
                )
        except (FileNotFoundError, NotADirectoryError) as exc:
            self._summary_label.setText(str(exc))
            return

        self._report_options_widget.remember_current_preset()
        self._populate_results(summary)

    def _start_background_export(
        self,
        input_folder: str,
        output_folder: str,
        *,
        files: list[Path] | None = None,
        report_options: ReportOptions,
        overwrite_mode: str,
    ) -> None:
        """Run batch project-PDF export in a worker thread for the default exporter path."""
        from ui.workers.batch_project_pdf_export_worker import (  # noqa: PLC0415
            BatchProjectPDFExportWorker,
        )

        worker = BatchProjectPDFExportWorker(
            input_folder=input_folder or None,
            output_folder=output_folder,
            files=files,
            report_options=report_options,
            overwrite_mode=overwrite_mode,
        )
        thread = QThread(self)
        worker.moveToThread(thread)
        worker.progress.connect(self._on_export_progress)
        worker.completed.connect(self._on_background_export_completed)
        worker.failed.connect(self._on_background_export_failed)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(self._on_export_worker_finished)
        thread.started.connect(
            lambda: QMetaObject.invokeMethod(worker, "run", Qt.ConnectionType.QueuedConnection)
        )
        self._export_thread = thread
        self._set_export_busy(True)
        thread.start()

    def _on_export_progress(self, position: int, total: int, path: str) -> None:
        """Show which project is being exported."""
        self._summary_label.setText(
            tr("Exporting {position} of {total}: {name}…").format(
                position=position, total=total, name=Path(path).name
            )
        )
        row = self._row_for(Path(path))
        if row is not None:
            self._set_cell(row, _STATUS_COLUMN, tr("exporting…"))

    def _on_background_export_completed(self, summary: BatchProjectPDFSummary) -> None:
        """Apply background export results to the dialog."""
        self._report_options_widget.remember_current_preset()
        self._populate_results(summary)

    def _on_background_export_failed(self, message: str) -> None:
        """Show a batch project-PDF export failure."""
        self._summary_label.setText(message)
        self._clear_results()

    def _on_export_worker_finished(self) -> None:
        """Reset UI state after the worker finishes."""
        self._export_thread = None
        self._set_export_busy(False)

    def _set_export_busy(self, busy: bool) -> None:
        """Enable or disable interactive controls while export is running."""
        self._choose_files_button.setEnabled(not busy)
        self._browse_input_button.setEnabled(not busy)
        self._browse_output_button.setEnabled(not busy)
        self._overwrite_mode_combo.setEnabled(not busy)
        self._report_options_widget.setEnabled(not busy)
        self._results_table.setEnabled(not busy)
        self._update_selection_state()
        if busy:
            self._summary_label.setText(tr("Exporting project PDFs…"))

    def _current_report_options(self) -> ReportOptions:
        """Return the report content options selected in the dialog."""
        return self._report_options_widget.report_options()

    # ------------------------------------------------------------------
    # Results
    # ------------------------------------------------------------------

    def _row_for(self, path: Path) -> int | None:
        key = _path_key(path)
        for row in range(self._results_table.rowCount()):
            item = self._results_table.item(row, 0)
            if (
                item is not None
                and item.data(_PATH_ROLE)
                and _path_key(item.data(_PATH_ROLE)) == key
            ):
                return row
        return None

    def _set_cell(self, row: int, column: int, text: str) -> None:
        item = self._results_table.item(row, column)
        if item is None:
            self._results_table.setItem(row, column, QTableWidgetItem(text))
        else:
            item.setText(text)

    def _clear_results(self) -> None:
        """Forget the outcome of an earlier export (the project list stays)."""
        rows_to_drop = []
        for row in range(self._results_table.rowCount()):
            if self._file_item(row) is None:
                rows_to_drop.append(row)  # a row added only to show a result
                continue
            for column in (_STATUS_COLUMN, _REASON_COLUMN, _OUTPUT_COLUMN):
                self._set_cell(row, column, "")
        for row in reversed(rows_to_drop):
            self._results_table.removeRow(row)

    def _populate_results(self, summary: BatchProjectPDFSummary) -> None:
        """Show each project's outcome in its row, and the counts below the options."""
        self._populating = True
        try:
            for result in summary.results:
                row = self._row_for(result.path)
                if row is None:
                    row = self._results_table.rowCount()
                    self._results_table.insertRow(row)
                    name_item = QTableWidgetItem(result.path.name)
                    name_item.setToolTip(str(result.path))
                    self._results_table.setItem(row, 0, name_item)
                self._set_cell(row, _STATUS_COLUMN, tr(result.status.value))
                self._set_cell(row, _REASON_COLUMN, tr(result.reason))
                output_text = str(result.output_path) if result.output_path is not None else ""
                self._set_cell(row, _OUTPUT_COLUMN, output_text)
        finally:
            self._populating = False

        self._summary_label.setText(
            f"{tr('Projects processed')}: {summary.total_found}\n"
            f"{tr('Exported')}: {summary.exported} | {tr('Skipped')}: {summary.skipped}"
            f" | {tr('Failed')}: {summary.failed}"
        )
