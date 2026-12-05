from ui.reusable_ui_elements import open_form
import tkinter as tk
from tkinter import ttk, messagebox

from ui.modules.module import Module, ROW_LIMIT
import src.persons as persons

class Person_modul(Module):

    def __init__(self, root):
        super().__init__(root)
        self.des = ["person_id", "personal_id_number", "first_name", "last_name"]

    def add(self):
        person = open_form(self.root,"Add Personal Info", [
            ("personal_id_number", "Personal identification number", str),
            ("first_name", "First name", str),
            ("last_name", "Last name", str)
        ])
 
        if(person is None):
            return

        try:
            persons.add_person(person[0], person[1], person[2])
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
    def edit(self,tree):
        if not self.selected:
            return

        vals = tree.item(self.selected, "values")

        person = open_form(self.root,"Edit Personal Info", [
            ("person_id", "Person ID (read-only ID)", int),
            ("personal_id_number", "Personal identification number", str),
            ("first_name", "First name", str),
            ("last_name", "Last name", str)
        ], {
            "person_id": vals[0],
            "personal_id_number": vals[1],
            "first_name": vals[2],
            "last_name": vals[3]
        })
        if(person is None):
            return

        try:
            persons.update_person(self.selected, person[1], person[2], person[3])
            tree.item(self.selected, values=(self.selected, person[1], person[2], person[3]))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def delete(self):
        if not self.selected:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this person?"
        ):
            return

        try:
            persons.delete_person(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

        self.selected = None

    def load(self):
        self.total = persons.count_persons()
        return persons.list_persons(ROW_LIMIT)

    def show_age(self):
        if not self.selected:
            return
        try:
            age = persons.get_person_age(self.selected)
            messagebox.showinfo("Age", f"Age: {age} years")
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def show_sex(self):
        if not self.selected:
            return
        try:
            sex = persons.get_person_sex(self.selected)
            messagebox.showinfo("Sex", f"Sex: {sex}")
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))