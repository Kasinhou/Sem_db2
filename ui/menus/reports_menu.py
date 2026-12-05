from tkinter import messagebox, ttk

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
            text="Average Call Duration",
            command=self.show_operator_average_call_duration
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Longest Closed Cases",
            command=self.show_longest_closed_cases
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Top Units per Year",
            command=self.show_top_units_per_year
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
            text="Case Summary",
            command=self.show_case_summary
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons2,
            text="File Statistics",
            command=self.show_file_statistics
        ).pack(side="left", padx=(0, 10))

        self.tree = setup_table(
            self.root,
            ["Rank", "Person ID", "Username", "Handled Calls"]
        )

    def show_operator_call_ranking(self):
        params = open_form(
            self.root,
            "Operator Call Ranking",
            [
                ("rank_limit", "Show operators through rank", int),
                ("months", "Last months (empty = all)", int),
            ],
            {"rank_limit": 10}
        )
        if params is None:
            return

        try:
            rows = reports.rank_operators_by_calls(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Rank", "Person ID", "Username", "Handled Calls"],
            rows
        )

    def show_unit_fault_summary(self):
        params = open_form(
            self.root,
            "Unit Fault Summary",
            [
                ("system_group_id", "System group ID (empty = all)", int),
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.unit_fault_summary(*params)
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
        params = open_form(
            self.root,
            "Yearly Regional Call Load",
            [
                ("year", "Year (empty = all)", int),
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.yearly_regional_call_load(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Year", "System Group ID", "Region", "Total Calls", "Call Share (%)"],
            rows
        )

    def show_most_used_equipment(self):
        params = open_form(
            self.root,
            "Most Used Equipment",
            [
                ("unit_type", "Unit type (AMB / FIRE / POLICE / RESCUE / AIR, empty = all)", str),
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.most_used_equipment(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Unit Type", "Equipment", "Usage Count"],
            rows
        )

    def show_weather_analysis(self):
        params = open_form(
            self.root,
            "Analyze Weather",
            [
                ("weather_type", "Analyze (CONDITION / TEMPERATURE / WIND)", str),
                ("step", "Range width (°C or km/h)", int),
            ],
            {"weather_type": "CONDITION", "step": 10}
        )
        if params is None:
            return

        try:
            rows = reports.weather_distribution(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Weather", "Case Count"],
            rows
        )

    def show_operator_average_call_duration(self):
        params = open_form(
            self.root,
            "Average Call Duration",
            [
                ("months", "Last months", int),
            ],
            {"months": 1}
        )
        if params is None:
            return

        try:
            rows = reports.operator_average_call_duration(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Username", "Average Call Duration (seconds)"],
            rows
        )

    def show_longest_closed_cases(self):
        params = open_form(
            self.root,
            "Longest Closed Cases",
            [
                ("top", "Number of cases", int),
            ],
            {"top": 10}
        )
        if params is None:
            return

        try:
            rows = reports.longest_closed_cases(*params)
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

    def show_top_units_per_year(self):
        params = open_form(
            self.root,
            "Top Units per Year",
            [
                ("top", "Units per year", int),
                ("year", "Year (empty = all)", int),
            ],
            {"top": 5}
        )
        if params is None:
            return

        try:
            rows = reports.top_units_per_year(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Year", "Rank", "Unit ID", "Unit Type", "Assignments"],
            rows
        )

    def show_call_status_distribution(self):
        params = open_form(
            self.root,
            "Call Status Distribution",
            [
                ("months", "Last months (empty = all)", int),
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.call_status_distribution(*params)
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
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.busiest_hours(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Day", "Hour", "Call Count"],
            rows
        )

    def show_case_summary(self):
        params = open_form(
            self.root,
            "Case Summary",
            [
                ("case_id", "Case ID", int),
            ],
            {}
        )
        if params is None:
            return

        try:
            rows = reports.case_summary(*params)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Case ID", "Status", "Opened At", "Closed At", "Calls", "Units", "Notes"],
            rows
        )

    def show_file_statistics(self):
        try:
            rows = reports.file_statistics()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        self._show_rows(
            ["Source", "Files", "Total (KB)", "Average (KB)", "Largest (KB)"],
            rows
        )

    def _show_rows(self, columns, rows):
        update_table_columns(self.tree, columns)
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", values=row)
