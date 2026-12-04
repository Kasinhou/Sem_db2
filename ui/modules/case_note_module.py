from datetime import datetime
from tkinter import messagebox

import src.case_notes as case_notes
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form


class Case_note_module(Module):
    def __init__(self, root, case_file_module):
        super().__init__(root)
        self.case_file_module = case_file_module
        self.des = ["note_id", "case_id", "operator_id", "note_text", "created_at"]

    def add(self):
        if not self.case_file_module.selected:
            return

        case_id, operator_id = self.case_file_module.selected
        record = open_form(self.root, "Add Case Note", [
            ("note_text", "Note text", str),
            ("created_at", "Created at", datetime),
        ])
        if record is None:
            return
        note_text, created_at = record
        if not note_text:
            messagebox.showwarning(
                "Missing note", "Note text cannot be empty.", parent=self.root
            )
            return

        try:
            case_notes.add_case_note(
                int(case_id), int(operator_id), note_text, created_at
            )
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def edit(self, tree):
        if self.selected is None:
            return

        vals = tree.item(self.selected, "values")
        record = open_form(self.root, "Edit Case Note", [
            ("note_text", "Note text", str),
            ("created_at", "Created at", datetime),
        ], {
            "note_text": vals[3],
            "created_at": vals[4],
        })
        if record is None:
            return
        note_text, created_at = record
        if not note_text:
            messagebox.showwarning(
                "Missing note", "Note text cannot be empty.", parent=self.root
            )
            return

        try:
            case_notes.update_case_note(int(self.selected), note_text, created_at)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this case note?",
            parent=self.root,
        ):
            return

        try:
            case_notes.delete_case_note(int(self.selected))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
        else:
            self.selected = None

    def load(self):
        if not self.case_file_module.selected:
            return []

        case_id, _created_by = self.case_file_module.selected
        try:
            rows = case_notes.list_case_notes(int(case_id))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return []

        return [tuple("" if value is None else value for value in row) for row in rows]
