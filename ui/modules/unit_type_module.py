from tkinter import messagebox

import src.unit_types as unit_types
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form


class Unit_type_module(Module):
    def __init__(self, root, group_module):
        super().__init__(root)
        self.system_group_module = group_module
        self.des = ["unit_type_id", "code", "name"]

    def add(self):
        unit_type = open_form(self.root, "Add Unit Type", [
            ("code", "Code", str),
            ("name", "Name", str)
        ])
        if unit_type is None:
            return

        try:
            unit_types.add_unit_type(*unit_type)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def edit(self, tree):
        if self.selected is None:
            return

        values = tree.item(self.selected, "values")
        unit_type = open_form(self.root, "Edit Unit Type", [
            ("code", "Code", str),
            ("name", "Name", str)
        ], {
            "code": values[1],
            "name": values[2]
        })
        if unit_type is None:
            return

        try:
            unit_types.update_unit_type(self.selected, *unit_type)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return

        tree.item(self.selected, values=(self.selected, *unit_type))

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this unit type?"
        ):
            return

        try:
            unit_types.delete_unit_type(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
        else:
            self.selected = None

    def load(self):
        return unit_types.list_unit_types()
