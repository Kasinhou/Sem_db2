from datetime import datetime
from tkinter import messagebox

import src.case_files as case_files
from ui.modules.module import Module, ROW_LIMIT
from ui.reusable_ui_elements import open_form


class Case_file_module(Module):
    def __init__(self, root, operator_module):
        super().__init__(root)
        self.operator_module = operator_module
        self.des = [
            "case_id",
            "created_by",
            "status",
            "opened_at",
            "closed_at",
            "weather_snapshot",
        ]

    def add(self):
        operator_id = self.operator_module.selected
        if operator_id is None or operator_id is False:
            return

        record = open_form(self.root, "Add Case File", [
            ("status", "Status (OPEN / ACTIVE / CLOSED / CANCELLED)", str),
            ("opened_at", "Opened at", datetime),
            ("closed_at", "Closed at (optional)", "optional_datetime"),
            ("weather_snapshot", "Weather snapshot", str),
        ])
        if record is None:
            return

        try:
            case_files.add_case_file(operator_id, *record)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def edit(self, tree):
        if not self.selected:
            return

        case_id, _created_by = self.selected
        vals = tree.item(case_id, "values")
        record = open_form(self.root, "Edit Case File", [
            ("status", "Status (OPEN / ACTIVE / CLOSED / CANCELLED)", str),
            ("opened_at", "Opened at", datetime),
            ("closed_at", "Closed at (optional)", "optional_datetime"),
            ("weather_snapshot", "Weather snapshot", str),
        ], {
            "status": vals[2],
            "opened_at": vals[3],
            "closed_at": vals[4] or None,
            "weather_snapshot": vals[5] or "",
        })
        if record is None:
            return

        try:
            case_files.update_case_file(int(case_id), *record)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def delete(self):
        if not self.selected:
            return

        case_id, _created_by = self.selected
        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this case file?",
            parent=self.root,
        ):
            return

        try:
            case_files.delete_case_file(int(case_id))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
        else:
            self.selected = None

    def load(self):
        self.total = None
        try:
            created_by = self.operator_module.selected or None
            rows = case_files.list_case_files(created_by, ROW_LIMIT)
            self.total = case_files.count_case_files(created_by)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return []

        return [tuple("" if value is None else value for value in row) for row in rows]
