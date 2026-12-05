from datetime import datetime
from tkinter import messagebox

import src.fault_reports as fault_reports
from ui.modules.module import Module, ROW_LIMIT
from ui.reusable_ui_elements import open_form


class Fault_report_module(Module):
    def __init__(self, root, operator_module):
        super().__init__(root)
        self.operator_module = operator_module
        self.des = [
            "fault_id",
            "unit_id",
            "reported_by",
            "status",
            "reported_at",
            "resolved_at",
        ]

    def add(self):
        operator_id = self.operator_module.selected
        if operator_id is None:
            return

        record = open_form(self.root, "Add Fault Report", [
            ("unit_id", "Unit ID", int),
            ("status", "Status (OPEN / IN_PROGRESS / RESOLVED)", str),
            ("reported_at", "Reported at", datetime),
            ("resolved_at", "Resolved at (optional)", "optional_datetime"),
        ])
        if record is None:
            return

        try:
            fault_reports.add_fault_report(operator_id, *record)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def edit(self, tree):
        if self.selected is None:
            return

        vals = tree.item(self.selected, "values")
        record = open_form(self.root, "Edit Fault Report", [
            ("unit_id", "Unit ID", int),
            ("status", "Status (OPEN / IN_PROGRESS / RESOLVED)", str),
            ("reported_at", "Reported at", datetime),
            ("resolved_at", "Resolved at (optional)", "optional_datetime"),
        ], {
            "unit_id": vals[1],
            "status": vals[3],
            "reported_at": vals[4],
            "resolved_at": vals[5] or None,
        })
        if record is None:
            return

        try:
            fault_reports.update_fault_report(self.selected, *record)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this fault report?",
            parent=self.root,
        ):
            return

        try:
            fault_reports.delete_fault_report(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
        else:
            self.selected = None

    def load(self):
        self.total = None
        try:
            reported_by = self.operator_module.selected or None
            rows = fault_reports.list_fault_reports(reported_by, ROW_LIMIT)
            self.total = fault_reports.count_fault_reports(reported_by)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return []

        return [tuple("" if value is None else value for value in row) for row in rows]
