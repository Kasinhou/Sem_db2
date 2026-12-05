import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

import src.reports as reports
from ui.reusable_ui_elements import setup_table, update_table_columns, open_form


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

        ttk.Button(
            buttons,
            text="Analyze Weather",
            command=self.show_weather_analysis
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Average Call Duration (Last Month)",
            command=self.show_operator_average_call_duration
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Longest Closed Cases (Top 10)",
            command=self.show_longest_closed_cases
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Top 5 Units by Calls per Year",
            command=self.show_top_units_by_calls_per_year
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Call Status Distribution",
            command=self.show_call_status_distribution
        ).pack(side="left", padx=(0, 10))

        # druhy riadok, do jedneho sa vsetky tlacidla nezmestia
        buttons2 = ttk.Frame(self.root, padding=(15, 0, 15, 15))
        buttons2.pack(fill="x")

        ttk.Button(
            buttons2,
            text="Nearest Available Units",
            command=self.show_nearest_units
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons2,
            text="Calls per Month / Day",
            command=self.show_calls_per_period
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons2,
            text="Busiest Hour per Weekday",
            command=self.show_busiest_hours
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons2,
            text="Operator Card",
            command=self.show_operator_card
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

    def show_weather_analysis(self):
        dialog = tk.Toplevel(self.root.winfo_toplevel())
        dialog.title("Analyze Weather")
        dialog.transient(self.root.winfo_toplevel())
        dialog.grab_set()

        ttk.Label(
            dialog,
            text="Choose what to analyze:"
        ).pack(padx=15, pady=(15, 5))

        analysis = tk.StringVar(value="Weather condition")
        ttk.Combobox(
            dialog,
            textvariable=analysis,
            values=("Weather condition", "Temperature", "Wind speed"),
            state="readonly"
        ).pack(fill="x", padx=15, pady=5)

        def run_analysis():
            selected = analysis.get()
            dialog.destroy()

            report_options = {
                "Weather condition": (
                    "condition",
                    ["Weather Condition", "Case Count"]
                ),
                "Temperature": (
                    "temperature",
                    ["Temperature Range", "Case Count"]
                ),
                "Wind speed": (
                    "wind",
                    ["Wind Range", "Case Count"]
                ),
            }
            analysis_type, columns = report_options[selected]

            try:
                rows = reports.weather_analysis(analysis_type)
            except Exception as exc:
                messagebox.showerror("Database error", str(exc), parent=self.root)
                return

            self._show_rows(columns, rows)

        ttk.Button(
            dialog,
            text="Analyze",
            command=run_analysis
        ).pack(padx=15, pady=(5, 15))

    def show_operator_average_call_duration(self):
        try:
            rows = reports.operator_average_call_duration_last_month()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Username", "Average Call Duration (seconds)"],
            rows
        )

    def show_longest_closed_cases(self):
        try:
            rows = reports.longest_closed_cases()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            [
                "Rank",
                "Case ID",
                "Created By",
                "Status",
                "Opened At",
                "Closed At",
                "Duration (hours)"
            ],
            rows
        )

    def show_top_units_by_calls_per_year(self):
        try:
            rows = reports.top_units_by_calls_per_year()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Year", "Rank", "Unit ID", "Unit Type", "Total Calls"],
            rows
        )

    def show_call_status_distribution(self):
        try:
            rows = reports.call_status_distribution()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Call Status", "Total Calls", "Call Share (%)"],
            rows
        )

    def show_nearest_units(self):
        params = open_form(
            self.root,
            "Nearest Available Units",
            [
                ("cases", "Newest open cases", int),
                ("top", "Units per case", int),
                ("unit_type", "Unit type (AMB / FIRE / POLICE / RESCUE / AIR, empty = all)", str),
            ],
            {"cases": 10, "top": 3}
        )
        if params is None:
            return

        try:
            rows = reports.nearest_units(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            [
                "Case ID",
                "Opened At",
                "Incident Position",
                "Unit Rank",
                "Unit ID",
                "Unit Type",
                "Unit Position",
                "Distance (km)"
            ],
            rows
        )

    def show_calls_per_period(self):
        params = open_form(
            self.root,
            "Calls per Month / Day",
            [
                ("months", "Last months", int),
                ("group_by", "Group by (MONTH / DAY)", str),
            ],
            {"months": 12, "group_by": "MONTH"}
        )
        if params is None:
            return

        try:
            rows = reports.calls_per_period(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Period", "Call Count", "Average Duration (s)", "Moving Average (3)"],
            rows
        )

    def show_busiest_hours(self):
        params = open_form(
            self.root,
            "Busiest Hour per Weekday",
            [
                ("months", "Last months (empty = all)", int),
                ("top", "Hours per day", int),
            ],
            {"top": 1}
        )
        if params is None:
            return

        try:
            rows = reports.busiest_hours(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Day", "Hour Rank", "Hour", "Call Count", "Share of Day (%)"],
            rows
        )

    def show_operator_card(self):
        params = open_form(
            self.root,
            "Operator Card",
            [
                ("operator_id", "Operator ID", int),
                ("months", "Last months (empty = all)", int),
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.operator_card(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            [
                "Username",
                "Name",
                "System Group",
                "Calls",
                "Completed",
                "Missed",
                "Average Duration (s)",
                "Last Call",
                "Cases Created"
            ],
            rows
        )

    def _show_rows(self, columns, rows):
        update_table_columns(self.tree, columns)
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", values=row)
