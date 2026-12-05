import tkinter as tk
from tkinter import messagebox, ttk

import src.contacts as contacts
from ui.modules.module import Module, ROW_LIMIT
from ui.reusable_ui_elements import open_form


class Contact_module(Module):
    def __init__(self, root, person_module):
        super().__init__(root)
        self.des = ["person_id", "phone_numbers"]
        self.person_modul = person_module

    def _request_phone_number(self, title, initial=None):
        result = open_form(self.root, title, [
            ("phone_number", "Phone number", str)
        ], initial)
        if result is None:
            return None

        phone_number = result[0]
        if not phone_number:
            messagebox.showwarning(
                "Invalid phone number",
                "A phone number is required."
            )
            return None
        if len(phone_number) > 20:
            messagebox.showwarning(
                "Invalid phone number",
                "Phone numbers must be 20 characters or fewer."
            )
            return None
        return phone_number

    def add(self):
        person_id = self.person_modul.selected
        if person_id is None:
            return

        phone_number = self._request_phone_number("Add Contact")
        if phone_number is None:
            return

        try:
            contacts.add_contact(person_id, phone_number)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def add_phone_number(self):
        if self.selected is None:
            return

        phone_number = self._request_phone_number("Add Phone Number")
        if phone_number is None:
            return

        try:
            contacts.add_phone_number(self.selected, phone_number)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def manage_phone_numbers(self, on_change=None):
        if self.selected is None:
            return

        person_id = self.selected
        window = tk.Toplevel(self.root)
        window.title(f"Phone Numbers for Contact {person_id}")
        window.transient(self.root)
        window.grab_set()

        list_frame = ttk.Frame(window, padding=10)
        list_frame.pack(fill="both", expand=True)

        phone_list = tk.Listbox(list_frame, height=10, width=35)
        phone_list.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            list_frame, orient="vertical", command=phone_list.yview
        )
        scrollbar.pack(side="right", fill="y")
        phone_list.configure(yscrollcommand=scrollbar.set)

        actions = ttk.Frame(window, padding=(10, 0, 10, 10))
        actions.pack(fill="x")
        edit_button = ttk.Button(actions, text="Edit", state="disabled")
        delete_button = ttk.Button(actions, text="Delete", state="disabled")

        def selected_phone_number():
            selection = phone_list.curselection()
            if not selection:
                return None
            return phone_list.get(selection[0])

        def update_selection_state(event=None):
            state = "normal" if selected_phone_number() is not None else "disabled"
            edit_button.config(state=state)
            delete_button.config(state=state)

        def refresh(select_phone_number=None):
            try:
                phone_numbers = contacts.list_phone_numbers(person_id)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            phone_list.delete(0, tk.END)
            for phone_number in phone_numbers:
                phone_list.insert(tk.END, phone_number)

            if select_phone_number in phone_numbers:
                index = phone_numbers.index(select_phone_number)
                phone_list.selection_set(index)
                phone_list.activate(index)

            update_selection_state()

        def add_phone_number():
            phone_number = self._request_phone_number("Add Phone Number")
            if phone_number is None:
                return

            try:
                contacts.add_phone_number(person_id, phone_number)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            refresh(phone_number)
            if on_change is not None:
                on_change()

        def edit_phone_number():
            old_phone_number = selected_phone_number()
            if old_phone_number is None:
                return

            new_phone_number = self._request_phone_number(
                "Edit Phone Number",
                {"phone_number": old_phone_number}
            )
            if new_phone_number is None:
                return

            try:
                contacts.update_phone_number(
                    person_id, old_phone_number, new_phone_number
                )
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            refresh(new_phone_number)
            if on_change is not None:
                on_change()

        def delete_phone_number():
            phone_number = selected_phone_number()
            if phone_number is None:
                return
            if not messagebox.askyesno(
                "Confirm delete",
                f"Delete phone number {phone_number}?",
                parent=window
            ):
                return

            try:
                contacts.delete_phone_number(person_id, phone_number)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            refresh()
            if on_change is not None:
                on_change()

        edit_button.config(command=edit_phone_number)
        delete_button.config(command=delete_phone_number)
        ttk.Button(
            actions, text="Add", command=add_phone_number
        ).pack(side="left", padx=(0, 5))
        edit_button.pack(side="left", padx=5)
        delete_button.pack(side="left", padx=5)
        phone_list.bind("<<ListboxSelect>>", update_selection_state)

        refresh()

    def edit(self, tree):
        self.manage_phone_numbers()

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this contact?"
        ):
            return

        try:
            contacts.delete_contact(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
        else:
            self.selected = None

    def load(self):
        self.total = contacts.count_contacts()
        return contacts.list_contacts(ROW_LIMIT)
