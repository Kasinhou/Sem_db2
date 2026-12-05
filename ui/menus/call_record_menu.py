from tkinter import ttk

from ui.reusable_ui_elements import setup_table, show_row_count


# CALL_RECORD - telefonicky hovor, hlavna faktova tabulka
class Call_record_menu:
    def __init__(self, root, call_record_module, operator_module):
        self.root = root

        self.call_record_module = call_record_module
        # bez vybraneho operatora sa zobrazia vsetky hovory
        operator_module.selected = None

        self.create()

    def create(self):
        header = ttk.Frame(self.root, padding=15)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Call Record Manager",
            font=("Arial", 18, "bold")
        ).pack(anchor="w")

        # Main actions
        top_buttons = ttk.Frame(self.root, padding=(15, 0, 15, 15))
        top_buttons.pack(fill="x")

        ttk.Button(
            top_buttons,
            text="Add Call Record",
            command=lambda: (
                self.call_record_module.add(),
                self.load_data()
            )
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            top_buttons,
            text="Refresh",
            command=self.load_data
        ).pack(side="left")

        self.action_buttons = []
        # Table
        self.tree = setup_table(self.root, self.call_record_module.des)
        self.load_data()
        self.tree.bind(
            "<<TreeviewSelect>>",
            self.on_selected
        )

        # Actions for the selected call
        actions = ttk.LabelFrame(
            self.root,
            text="Selected data Actions",
            padding=10
        )
        actions.pack(fill="x", padx=15, pady=15)

        buttons = [
            ("Edit", self.edit_data),
            ("Delete", self.delete_data)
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

    def load_data(self):
        self.tree.delete(*self.tree.get_children())

        rows = self.call_record_module.load()
        for row in rows:
            self.tree.insert("", "end", iid=row[0], values=row)
        show_row_count(self.tree, len(rows), self.call_record_module.total)

        self.call_record_module.selected = None
        for button in self.action_buttons:
            button.config(state="disabled")

    def on_selected(self, event=None):
        selected = self.tree.selection()

        if selected:
            self.call_record_module.selected = int(selected[0])
            for button in self.action_buttons:
                button.config(state="normal")
        else:
            self.call_record_module.selected = None
            for button in self.action_buttons:
                button.config(state="disabled")

    def edit_data(self):
        self.call_record_module.edit(self.tree)

    def delete_data(self):
        self.call_record_module.delete()
        self.load_data()
