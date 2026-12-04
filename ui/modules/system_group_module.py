from tkinter import messagebox

import src.system_groups as system_groups
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form


class System_group_module(Module):
    def __init__(self, root):
        super().__init__(root)
        self.des = ["system_group_id", "parent_group_id", "name", "region"]

    def add(self):
        group = open_form(self.root, "Add System Group", [
            ("parent_group_id", "Parent group ID (optional)", int),
            ("name", "Name", str),
            ("region", "Region", str)
        ])
        if group is None:
            return

        try:
            system_groups.add_group(*group)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def edit(self, tree):
        if self.selected is None:
            return

        values = tree.item(self.selected, "values")
        group = open_form(self.root, "Edit System Group", [
            ("parent_group_id", "Parent group ID (optional)", int),
            ("name", "Name", str),
            ("region", "Region", str)
        ], {
            "parent_group_id": values[1],
            "name": values[2],
            "region": values[3]
        })
        if group is None:
            return

        try:
            system_groups.update_group(self.selected, *group)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return

        tree.item(self.selected, values=(self.selected, *group))

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this system group?"
        ):
            return

        try:
            system_groups.delete_group(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
        else:
            self.selected = None

    def load(self):
        return system_groups.list_groups()
