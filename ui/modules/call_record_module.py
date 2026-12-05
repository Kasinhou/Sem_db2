from datetime import datetime
from tkinter import messagebox

import src.call_records as call_records
from ui.modules.module import Module, ROW_LIMIT
from ui.reusable_ui_elements import open_form


class Call_record_module(Module):
    def __init__(self, root, operator_module):
        super().__init__(root)
        self.operator_module = operator_module
        self.des = ["call_id", "contact_id", "unit_id", "operator_id", "case_id", "call_datetime", "duration_seconds", "status"]

    # bez vybraneho operatora (Call Record menu) sa operator zada vo formulari
    def add(self):
        fields = [
            ("contact_id", "Contact ID (or Unit ID)", int),
            ("unit_id", "Unit ID (or Contact ID)", int),
            ("case_id", "Case ID (optional)", int),
            ("call_datetime", "Call Datetime", datetime),
            ("duration_seconds", "Duration seconds", int),
            ("status", "Status (COMPLETED / MISSED / TRANSFERRED / DROPPED)", str)
        ]
        operator_id = self.operator_module.selected
        if not operator_id:
            fields.insert(2, ("operator_id", "Operator ID", int))

        record = open_form(self.root, "Add Call Record", fields)
        if record is None:
            return

        if operator_id:
            contact_id, unit_id, case_id, call_datetime, duration, status = record
        else:
            contact_id, unit_id, operator_id, case_id, call_datetime, duration, status = record

        try:
            call_records.add_call(contact_id, unit_id, operator_id, case_id, call_datetime, duration, status)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def edit(self, tree):
        if not self.selected:
            return

        vals = tree.item(self.selected, "values")

        record = open_form(self.root, "Edit Call Record", [
            ("contact_id", "Contact ID (or Unit ID)", int),
            ("unit_id", "Unit ID (or Contact ID)", int),
            ("operator_id", "Operator ID", int),
            ("case_id", "Case ID (optional)", int),
            ("call_datetime", "Call Datetime", datetime),
            ("duration_seconds", "Duration seconds", int),
            ("status", "Status (COMPLETED / MISSED / TRANSFERRED / DROPPED)", str)
        ], {
            "contact_id": vals[1] or None,
            "unit_id": vals[2] or None,
            "operator_id": vals[3],
            "case_id": vals[4] or None,
            "call_datetime": vals[5],
            "duration_seconds": vals[6],
            "status": vals[7]
        })
        if record is None:
            return

        try:
            call_records.update_call(self.selected, *record)
            tree.item(self.selected, values=(self.selected, *record))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def delete(self):
        if not self.selected:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this call record?"
        ):
            return

        try:
            call_records.delete_call(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

        self.selected = None

    # s vybranym operatorom (Report menu) len jeho hovory, inak vsetky
    def load(self):
        self.total = None
        try:
            operator_id = self.operator_module.selected or None
            rows = call_records.list_calls(operator_id, ROW_LIMIT)
            self.total = call_records.count_calls(operator_id)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return []
        # None sa v tabulke zobrazi ako prazdna bunka
        return [tuple("" if v is None else v for v in row) for row in rows]
