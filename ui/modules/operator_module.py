import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import src.operators as operators
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form


class Operator_modul(Module):

    def __init__(self, root, person_module):
        super().__init__(root)
        self.des = ["person_id", "system_group_id", "username", "role", "active"]
        self.person_modul = person_module

    def add(self):
        if not self.person_modul.selected:
            return

        operator = open_form(self.root, "Add Operator", [
            ("system_group_id", "System group ID", int),
            ("username", "Username", str),
            ("role", "Role (DISPATCHER / SUPERVISOR / ADMIN)", str),
            ("active", "Active (Y / N)", str)
        ])
        if operator is None:
            return

        try:
            operators.add_operator(
                self.person_modul.selected, operator[0],
                operator[1], operator[2], operator[3]
            )
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def edit(self, tree):
        if not self.selected:
            return

        vals = tree.item(self.selected, "values")

        operator = open_form(self.root, "Edit Operator Info", [
            ("person_id", "Person ID (read-only ID)", int),
            ("system_group_id", "System group ID", int),
            ("username", "Username", str),
            ("role", "Role (DISPATCHER / SUPERVISOR / ADMIN)", str),
            ("active", "Active (Y / N)", str)
        ], {
            "person_id": vals[0],
            "system_group_id": vals[1],
            "username": vals[2],
            "role": vals[3],
            "active": vals[4]
        })
        if operator is None:
            return

        try:
            operators.update_operator(
                self.selected, operator[1], operator[2],
                operator[3], operator[4]
            )
            tree.item(self.selected, values=(operator[0], operator[1], *operator[2:]))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def delete(self):
        if not self.selected:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this operator?"
        ):
            return

        try:
            operators.delete_operator(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

        self.selected = None

    def show_xml(self):
        if not self.selected:
            return

        try:
            xml = operators.get_operator_xml(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return

        if xml is None:
            messagebox.showerror("XML", f"Operator {self.selected} not found")
            return

        # WINDOW to display the XML content
        window = tk.Toplevel(self.root)
        window.title(f"XML for Operator {self.selected}")
        window.geometry("700x500")

        person_id = self.selected
        ttk.Button(
            window,
            text="Save",
            command=lambda: self._save_xml(person_id, xml, window)
        ).pack(side="bottom", anchor="e", padx=10, pady=5)

        text = tk.Text(window, wrap="none", font=("Courier", 11))

        # Add scrollbars to the text
        scroll_y = ttk.Scrollbar(window, orient="vertical", command=text.yview)
        scroll_x = ttk.Scrollbar(window, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        text.pack(fill="both", expand=True)

        text.insert("1.0", xml)
        text.config(state="disabled")

    def export_xml(self):
        if not self.selected:
            return

        try:
            xml = operators.get_operator_xml(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return

        if xml is None:
            messagebox.showerror("XML", f"Operator {self.selected} not found")
            return

        self._save_xml(self.selected, xml, self.root)

    def _save_xml(self, person_id, xml, parent):
        # dialog na vyber miesta, kam sa XML ulozi na PC
        path = filedialog.asksaveasfilename(
            parent=parent,
            title="Save operator XML",
            defaultextension=".xml",
            initialfile=f"operator_{person_id}.xml",
            filetypes=[("XML files", "*.xml"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(xml)
        except OSError as exc:
            messagebox.showerror("Save error", str(exc), parent=parent)
            return

        messagebox.showinfo("XML", f"Saved to {path}", parent=parent)

    def load(self):
        return operators.list_operators()
