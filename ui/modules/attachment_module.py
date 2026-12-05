from tkinter import messagebox

import src.attachments as attachments
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form, open_file_content


class Attachment_module(Module):
    def __init__(self, root, case_file_module):
        super().__init__(root)
        self.case_file_module = case_file_module
        self.des = [
            "attachment_id",
            "entity_type",
            "entity_id",
            "attachment_type",
            "file_size_bytes",
            "uploaded_by",
        ]

    def add(self):
        if not self.case_file_module.selected:
            return

        case_id, uploaded_by = self.case_file_module.selected
        record = open_form(self.root, "Add Case File Attachment", [
            ("attachment_type", "Type (PHOTO / INVOICE_SCAN / RECORDING / DOCUMENT)", str),
            ("file_content", "File", "file"),
        ])
        if record is None:
            return
        attachment_type, file_path = record
        if not file_path:
            messagebox.showwarning(
                "Missing file", "Select a file to attach.", parent=self.root
            )
            return

        try:
            attachments.add_case_attachment(
                int(case_id), int(uploaded_by), attachment_type, file_path
            )
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def edit(self, tree):
        if self.selected is None:
            return

        vals = tree.item(self.selected, "values")
        record = open_form(self.root, "Edit Case File Attachment", [
            ("attachment_type", "Type (PHOTO / INVOICE_SCAN / RECORDING / DOCUMENT)", str),
            ("file_content", "Replace file (optional)", "file"),
        ], {
            "attachment_type": vals[3],
        })
        if record is None:
            return

        attachment_type, file_path = record
        try:
            attachments.update_case_attachment(
                int(self.selected), attachment_type, file_path
            )
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)

    def open_file(self):
        if self.selected is None:
            return

        try:
            content = attachments.get_file(int(self.selected))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return
        open_file_content(content, f"attachment_{self.selected}")

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this attachment?",
            parent=self.root,
        ):
            return

        try:
            attachments.delete_case_attachment(int(self.selected))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
        else:
            self.selected = None

    def load(self):
        if not self.case_file_module.selected:
            return []

        case_id, _created_by = self.case_file_module.selected
        try:
            rows = attachments.list_case_attachments(int(case_id))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return []

        return [tuple("" if value is None else value for value in row) for row in rows]
