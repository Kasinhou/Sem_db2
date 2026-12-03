from datetime import datetime
from tkinter import messagebox

import src.case_unit_assignments as assignments
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form


class Case_unit_assignment_module(Module):
    def __init__(self, root, case_file_module):
        super().__init__(root)
        self.case_file_module = case_file_module
        self.des = ["case_id", "unit_id", "dispatched_at", "arrived_at"]

    def add(self):
        if not self.case_file_module.selected:
            return

        case_id, _created_by = self.case_file_module.selected
        record = open_form(self.root, "Add Case Unit Assignment", [
            ("unit_id", "Unit ID", int),
            ("dispatched_at", "Dispatched at", datetime),
            ("arrived_at", "Arrived at (optional)", "optional_datetime"),
        ])
        if record is None:
            return

        try:
            assignments.add_assignment(int(case_id), *record)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def edit(self, tree):
        if not self.selected:
            return

        case_id, old_unit_id = self.selected
        item_id = f"{case_id}:{old_unit_id}"
        vals = tree.item(item_id, "values")
        record = open_form(self.root, "Edit Case Unit Assignment", [
            ("unit_id", "Unit ID", int),
            ("dispatched_at", "Dispatched at", datetime),
            ("arrived_at", "Arrived at (optional)", "optional_datetime"),
        ], {
            "unit_id": vals[1],
            "dispatched_at": vals[2],
            "arrived_at": vals[3] or None,
        })
        if record is None:
            return

        try:
            assignments.update_assignment(
                int(case_id), int(old_unit_id), *record
            )
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def delete(self):
        if not self.selected:
            return

        case_id, unit_id = self.selected
        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this case unit assignment?",
            parent=self.root,
        ):
            return

        try:
            assignments.delete_assignment(int(case_id), int(unit_id))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
        else:
            self.selected = None

    def load(self):
        if not self.case_file_module.selected:
            return []

        case_id, _created_by = self.case_file_module.selected
        try:
            rows = assignments.list_assignments(int(case_id))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return []

        return [tuple("" if value is None else value for value in row) for row in rows]
