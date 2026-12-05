import tkinter as tk
from tkinter import messagebox, ttk

import src.units as units
from ui.modules.module import Module
from ui.reusable_ui_elements import open_form, open_file_content


class Unit_module(Module):
    VALID_STATUSES = {
        "AVAILABLE",
        "DISPATCHED",
        "MAINTENANCE",
        "OUT_OF_SERVICE"
    }

    def __init__(self, root, group_module):
        super().__init__(root)
        self.system_group_module = group_module
        self.group_filter = None
        self.des = [
            "unit_id",
            "unit_type_id",
            "system_group_id",
            "status",
            "last_position",
            "equipment",
            "photo"
        ]

    def _normalize_unit(self, status, position, photo):
        if not status:
            raise ValueError("A unit status is required.")

        status = status.strip().upper()
        if status not in self.VALID_STATUSES:
            raise ValueError(
                "Status must be AVAILABLE, DISPATCHED, MAINTENANCE "
                "or OUT_OF_SERVICE."
            )

        return (
            status,
            position,
            photo
        )

    def _show_save_error(self, exc):
        if isinstance(exc, (ValueError, OSError)):
            messagebox.showwarning("Invalid unit", str(exc))
        else:
            messagebox.showerror("Database error", str(exc))

    def add(self):
        system_group_id = self.system_group_module.selected
        if system_group_id is None:
            return

        unit = open_form(self.root, "Add Unit", [
            ("unit_type_id", "Unit Type ID", int),
            (
                "status",
                "Status (AVAILABLE / DISPATCHED / MAINTENANCE / OUT_OF_SERVICE)",
                str
            ),
            (
                "last_position",
                "GPS (latitude, longitude, optional timestamp)",
                str
            ),
            ("photo", "Photo (optional)", "file")
        ])
        if unit is None:
            return

        try:
            unit_type_id = unit[0]
            status, position, photo = self._normalize_unit(
                *unit[1:]
            )
            units.add_unit(
                unit_type_id,
                system_group_id,
                status,
                position,
                photo
            )
        except Exception as exc:
            self._show_save_error(exc)

    def edit(self, tree):
        if self.selected is None:
            return

        values = tree.item(self.selected, "values")
        unit = open_form(self.root, "Edit Unit", [
            ("unit_type_id", "Unit Type ID", int),
            ("system_group_id", "System Group ID", int),
            (
                "status",
                "Status (AVAILABLE / DISPATCHED / MAINTENANCE / OUT_OF_SERVICE)",
                str
            ),
            (
                "last_position",
                "GPS (latitude, longitude, optional timestamp)",
                str
            ),
            ("photo", "Replace photo (optional)", "file")
        ], {
            "unit_type_id": values[1],
            "system_group_id": values[2],
            "status": values[3],
            "last_position": values[4]
        })
        if unit is None:
            return

        try:
            unit_type_id = unit[0]
            system_group_id = unit[1]
            status, position, photo = self._normalize_unit(
                *unit[2:]
            )
            units.update_unit(
                self.selected,
                unit_type_id,
                system_group_id,
                status,
                position,
                photo
            )
        except Exception as exc:
            self._show_save_error(exc)
            return

        photo_status = "Yes" if photo else values[6]
        tree.item(self.selected, values=(
            self.selected,
            unit_type_id,
            system_group_id,
            status,
            position or "",
            values[5],
            photo_status
        ))

    def show_photo(self):
        if self.selected is None:
            return

        try:
            photo = units.get_photo(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return
        open_file_content(photo, f"unit_{self.selected}_photo")

    def _request_equipment_item(self, title, initial=None):
        result = open_form(self.root, title, [
            ("equipment_item", "Equipment item", str)
        ], initial)
        if result is None:
            return None

        item = result[0]
        if not item:
            messagebox.showwarning(
                "Invalid equipment",
                "An equipment item is required."
            )
            return None
        if len(item) > 100:
            messagebox.showwarning(
                "Invalid equipment",
                "Equipment items must be 100 characters or fewer."
            )
            return None
        return item

    def manage_equipment(self, on_change=None):
        if self.selected is None:
            return

        unit_id = self.selected
        window = tk.Toplevel(self.root)
        window.title(f"Equipment for Unit {unit_id}")
        window.transient(self.root)
        window.grab_set()

        list_frame = ttk.Frame(window, padding=10)
        list_frame.pack(fill="both", expand=True)

        equipment_list = tk.Listbox(list_frame, height=10, width=35)
        equipment_list.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            list_frame, orient="vertical", command=equipment_list.yview
        )
        scrollbar.pack(side="right", fill="y")
        equipment_list.configure(yscrollcommand=scrollbar.set)

        actions = ttk.Frame(window, padding=(10, 0, 10, 10))
        actions.pack(fill="x")
        edit_button = ttk.Button(actions, text="Edit", state="disabled")
        delete_button = ttk.Button(actions, text="Delete", state="disabled")

        def selected_item():
            selection = equipment_list.curselection()
            if not selection:
                return None
            return equipment_list.get(selection[0])

        def update_selection_state(event=None):
            state = "normal" if selected_item() is not None else "disabled"
            edit_button.config(state=state)
            delete_button.config(state=state)

        def refresh(select_item=None):
            try:
                equipment = units.list_equipment(unit_id)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            equipment_list.delete(0, tk.END)
            for item in equipment:
                equipment_list.insert(tk.END, item)

            if select_item in equipment:
                index = equipment.index(select_item)
                equipment_list.selection_set(index)
                equipment_list.activate(index)

            update_selection_state()

        def add_item():
            item = self._request_equipment_item("Add Equipment")
            if item is None:
                return

            try:
                units.add_equipment(unit_id, item)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            refresh(item)
            if on_change is not None:
                on_change()

        def edit_item():
            old_item = selected_item()
            if old_item is None:
                return

            new_item = self._request_equipment_item(
                "Edit Equipment",
                {"equipment_item": old_item}
            )
            if new_item is None:
                return

            try:
                units.update_equipment(unit_id, old_item, new_item)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            refresh(new_item)
            if on_change is not None:
                on_change()

        def delete_item():
            item = selected_item()
            if item is None:
                return
            if not messagebox.askyesno(
                "Confirm delete",
                f"Delete equipment item {item}?",
                parent=window
            ):
                return

            try:
                units.delete_equipment(unit_id, item)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=window)
                return

            refresh()
            if on_change is not None:
                on_change()

        edit_button.config(command=edit_item)
        delete_button.config(command=delete_item)
        ttk.Button(actions, text="Add", command=add_item).pack(
            side="left", padx=(0, 5)
        )
        edit_button.pack(side="left", padx=5)
        delete_button.pack(side="left", padx=5)
        equipment_list.bind("<<ListboxSelect>>", update_selection_state)

        refresh()

    def delete(self):
        if self.selected is None:
            return

        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this unit?"
        ):
            return

        try:
            units.delete_unit(self.selected)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
        else:
            self.selected = None

    def load(self):
        return units.list_units(self.group_filter)

    def load_fault_summary(self, system_group_id=None):
        return units.list_unit_fault_summary(system_group_id)
