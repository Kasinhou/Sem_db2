from tkinter import ttk

from ui.reusable_ui_elements import setup_table, update_table_columns, show_row_count


# CASE_FILE - pripad/kauza a zaznamy k nemu priradene
class Case_file_menu:
    def __init__(self, root, case_file_module, operator_module, case_unit_module, attachment_module, case_note_module):
        self.root = root
        self.current_view = 0  # 0 - case files, 1 - case unit assignments, 2 - attachments, 3 - case notes

        self.case_file_module = case_file_module
        self.case_unit_module = case_unit_module
        self.attachment_module = attachment_module
        self.case_note_module = case_note_module
        # bez vybraneho operatora sa zobrazia vsetky pripady
        operator_module.selected = None

        self.modules = [self.case_file_module, self.case_unit_module, self.attachment_module, self.case_note_module]

        self.create()

    def create(self):
        header = ttk.Frame(self.root, padding=15)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Case File Manager",
            font=("Arial", 18, "bold")
        ).pack(anchor="w")

        # Main actions
        top_buttons = ttk.Frame(self.root, padding=(15, 0, 15, 15))
        top_buttons.pack(fill="x")

        ttk.Button(
            top_buttons,
            text="Add Case file",
            command=lambda: (
                self.case_file_module.add(),
                self.show_cases()
            )
        ).pack(side="left", padx=(0, 10))

        # zobrazuje, ku ktoremu pripadu patria podriadene tabulky
        self.case_label = ttk.Label(top_buttons, text="")
        self.case_label.pack(side="left", padx=20)

        # navrat z podriadenej tabulky na pripady, viditelne len mimo Case files
        self.back_button = ttk.Button(
            top_buttons,
            text="Back to Case files",
            command=self.show_cases
        )

        self.action_buttons = []
        # Table
        self.tree = setup_table(self.root, self.case_file_module.des)
        self.load_data()
        self.tree.bind(
            "<<TreeviewSelect>>",
            self.on_selected
        )

        # Actions for the selected row
        actions = ttk.LabelFrame(
            self.root,
            text="Selected data Actions",
            padding=10
        )
        actions.pack(fill="x", padx=15, pady=15)

        buttons = [
            ("Edit", self.edit_data),
            ("Delete", self.delete_data),
            ("Show Weather", self.case_file_module.show_weather),
            ("Add Case unit assignment", lambda: (self.case_unit_module.add(), self.show_view(1))),
            ("Get Case unit assignments", lambda: self.show_view(1)),
            ("Add Attachment", lambda: (self.attachment_module.add(), self.show_view(2))),
            ("Get Attachments", lambda: self.show_view(2)),
            ("Add Case note", lambda: (self.case_note_module.add(), self.show_view(3))),
            ("Get Case notes", lambda: self.show_view(3))
        ]

        for text, command in buttons:
            button = ttk.Button(
                actions,
                text=text,
                command=command,
                state="disabled"
            )
            button.pack(side="left", padx=5)
            self.action_buttons.append(button)

        self.update_ui_state()

    def load_data(self):
        self.tree.delete(*self.tree.get_children())

        module = self.modules[self.current_view]
        rows = module.load()
        for row in rows:
            # case_unit_assignment ma zlozeny kluc (case_id, unit_id), samotne case_id sa opakuje
            item_id = f"{row[0]}:{row[1]}" if self.current_view == 1 else row[0]
            self.tree.insert("", "end", iid=item_id, values=row)
        show_row_count(self.tree, len(rows), module.total, module, self.load_data)

        # vybrany pripad ostava, aby fungovali Add/Get pre podriadene tabulky
        self.modules[self.current_view].selected = None
        self.update_ui_state()

    def show_cases(self):
        self.case_file_module.selected = None
        self.show_view(0)

    def show_view(self, view):
        self.current_view = view
        update_table_columns(self.tree, self.modules[self.current_view].des)
        self.load_data()

    # Manages the visibility and state of all dynamic buttons based on current_view
    def update_ui_state(self):
        if not self.action_buttons:
            return

        case_selected = bool(self.case_file_module.selected)
        row_selected = bool(self.modules[self.current_view].selected)

        if self.current_view == 0 or not case_selected:
            self.case_label.config(text="")
        else:
            self.case_label.config(text=f"Case {self.case_file_module.selected[0]}")

        if self.current_view == 0:
            self.back_button.pack_forget()
        else:
            self.back_button.pack(side="left", before=self.case_label)

        # Edit (0), Delete (1) for the selected row in any view
        # Weather (2) only in Case files view, Add/Get (3 - 8) need a selected case
        for i, button in enumerate(self.action_buttons):
            # znova zabalit v poradi, aby sa tlacidla neprehadzovali
            button.pack_forget()
            if i == 2 and self.current_view != 0:
                continue
            button.pack(side="left", padx=5)

            if i in (0, 1):
                button.config(state="normal" if row_selected else "disabled")
            else:
                button.config(state="normal" if case_selected else "disabled")

    def on_selected(self, event=None):
        selected = self.tree.selection()

        if selected:
            if self.current_view == 0:
                values = self.tree.item(selected[0], "values")
                self.case_file_module.selected = (values[0], values[1])
            elif self.current_view == 1:
                values = self.tree.item(selected[0], "values")
                self.case_unit_module.selected = (values[0], values[1])
            else:
                self.modules[self.current_view].selected = int(selected[0])
        else:
            self.modules[self.current_view].selected = None

        self.update_ui_state()

    def edit_data(self):
        self.modules[self.current_view].edit(self.tree)
        # Case file si riadok obnovi sam, podriadene tabulky treba nacitat znova
        if self.current_view != 0:
            self.load_data()

    def delete_data(self):
        self.modules[self.current_view].delete()
        if self.current_view == 0:
            self.case_file_module.selected = None
        self.load_data()
