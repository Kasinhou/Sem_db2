from tkinter import messagebox, simpledialog, ttk

import src.reports as reports
from ui.reusable_ui_elements import setup_table, update_table_columns


class Reports_menu:
    def __init__(self, root):
        self.root = root
        self.create()

    def create(self):
        header = ttk.Frame(self.root, padding=15)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Reports",
            font=("Arial", 18, "bold")
        ).pack(anchor="w")

        buttons = ttk.Frame(self.root, padding=(15, 0, 15, 15))
        buttons.pack(fill="x")

        ttk.Button(
            buttons,
            text="Operator Call Ranking",
            command=self.show_operator_call_ranking
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Unit Fault Summary",
            command=self.show_unit_fault_summary
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Yearly Regional Call Load",
            command=self.show_yearly_regional_call_load
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Most Used Equipment",
            command=self.show_most_used_equipment
        ).pack(side="left", padx=(0, 10))

        self.tree = setup_table(
            self.root,
            ["Rank", "Person ID", "Username", "Handled Calls"]
        )

    def show_operator_call_ranking(self):
        rank_limit = simpledialog.askinteger(
            "Operator Call Ranking",
            "Show operators through rank:",
            parent=self.root,
            initialvalue=10,
            minvalue=1
        )
        if rank_limit is None:
            return

        try:
            rows = reports.rank_operators_by_calls(rank_limit)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Rank", "Person ID", "Username", "Handled Calls"],
            rows
        )

    def show_unit_fault_summary(self):
        try:
            rows = reports.unit_fault_summary()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            [
                "Unit ID",
                "Status",
                "Unit Type",
                "System Group",
                "Fault Count",
                "Resolved Faults",
                "Average Resolution Duration (hours)"
            ],
            rows
        )

    def show_yearly_regional_call_load(self):
        try:
            rows = reports.yearly_regional_call_load()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            [
                "Year",
                "System Group ID",
                "Region",
                "Total Calls",
                "Call Share (%)"
            ],
            rows
        )

    def show_most_used_equipment(self):
        try:
            rows = reports.most_used_equipment()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(["Unit Type", "Equipment", "Usage Count"], rows)

    def _show_rows(self, columns, rows):
        update_table_columns(self.tree, columns)
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", values=row)
