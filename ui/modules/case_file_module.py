import json
from datetime import datetime
from tkinter import messagebox

import src.case_files as case_files
from ui.modules.module import Module, ROW_LIMIT
from ui.reusable_ui_elements import open_form


# weather_snapshot {"temp_c", "condition", "wind_kmh"} -> "11°C, condition: CLOUDY"
def format_weather(weather):
    if not weather:
        return ""
    try:
        data = json.loads(weather)
    except ValueError:
        return weather

    formatted = f"{data.get('temp_c')}°C, condition: {data.get('condition')}, wind: {data['wind_kmh']}km/h"
    return formatted


# "49.2231, 18.7394" -> (49.2231, 18.7394), prazdne -> None
def parse_position(text):
    if not text:
        return None
    parts = [part.strip() for part in text.split(",")]
    if len(parts) != 2:
        raise ValueError("GPS position must be 'latitude, longitude'")
    return float(parts[0]), float(parts[1])


def position_text(position):
    return "" if position is None else f"{position[0]}, {position[1]}"


class Case_file_module(Module):
    def __init__(self, root, operator_module):
        super().__init__(root)
        self.operator_module = operator_module
        self.des = [
            "case_id",
            "created_by",
            "status",
            "opened_at",
            "closed_at",
            "incident_location",
            "weather_snapshot",
        ]

    # opened_at je aktualny cas, poloha je volitelna, pocasie sa stiahne podla GPS automaticky
    def add(self):
        fields = [
            ("status", "Status (OPEN / ACTIVE / CLOSED / CANCELLED)", str),
            ("opened_at", "Opened at", datetime),
            ("closed_at", "Closed at (required for CLOSED / CANCELLED)", "optional_datetime"),
            ("incident_location", "GPS (latitude, longitude), optional, e.g. 49.2231, 18.7394", str),
            ("weather_snapshot", "Weather snapshot JSON (optional)", str),
        ]

        # cez Data Manager created_by je ID vybraneho operatora
        created_by = self.operator_module.selected
        # cez Case Files sa vlozi do fields
        if not created_by:
            fields.insert(0, ("created_by", "Created by (Operator ID)", int))

        # opened_at je predvyplneny aktualnym casom, da sa zmenit
        record = open_form(self.root, "Add Case file", fields, {
            "status": "OPEN",
            "opened_at": datetime.now().replace(microsecond=0)
        })
        if record is None:
            return

        if created_by:
            status, opened_at, closed_at, location, weather_snapshot = record
        else:
            created_by, status, opened_at, closed_at, location, weather_snapshot = record

        try:
            incident_location = parse_position(location)
        except ValueError as exc:
            messagebox.showwarning("Invalid data", str(exc), parent=self.root)
            return

        try:
            weather_downloaded = case_files.add_case_file(
                created_by, status, opened_at, closed_at, incident_location, weather_snapshot
            )
        except ValueError as exc:
            messagebox.showwarning("Invalid data", str(exc), parent=self.root)
            return
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        if weather_downloaded is False:
            messagebox.showwarning("Weather", "Case created, but the weather API is unavailable", parent=self.root)

    # selected = (case_id, created_by), pouzivaju ho aj moduly priradene k pripadu
    def edit(self, tree):
        if not self.selected:
            return

        vals = tree.item(self.selected[0], "values")
        case_id = int(self.selected[0])

        try:
            weather_snapshot = case_files.get_weather(case_id)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        # when changing the position or opened_at, the weather will be updated automatically
        case_file = open_form(self.root, "Edit Case file", [
            ("status", "Status (OPEN / ACTIVE / CLOSED / CANCELLED)", str),
            ("opened_at", "Opened at", datetime),
            ("closed_at", "Closed at (required for CLOSED / CANCELLED)", "optional_datetime"),
            ("incident_location", "GPS (latitude, longitude), optional", str),
            ("weather_snapshot", "Weather snapshot JSON (optional)", str),
        ], {
            "status": vals[2],
            "opened_at": vals[3],
            "closed_at": vals[4] or None,
            "incident_location": vals[5],
            "weather_snapshot": weather_snapshot,
        })
        if case_file is None:
            return

        status, opened_at, closed_at, location, new_weather_snapshot = case_file
        try:
            incident_location = parse_position(location)
        except ValueError as exc:
            messagebox.showwarning("Invalid data", str(exc), parent=self.root)
            return

        try:
            weather_updated = case_files.update_case_file(
                case_id,
                status,
                opened_at,
                closed_at,
                incident_location,
                new_weather_snapshot,
                new_weather_snapshot != weather_snapshot,
            )
            weather = format_weather(case_files.get_weather(case_id))
        except ValueError as exc:
            messagebox.showwarning("Invalid data", str(exc), parent=self.root)
            return
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        # zmena je uz ulozena, chyba pri citani pocasia ju nesmie zamaskovat
        try:
            weather = format_weather(case_files.get_weather(case_id))
        except Exception:
            # stare pocasie plati, len ak sa nemenilo
            weather = vals[6] if weather_updated is None else ""

        #obnovenie jedného riadku v tabuľke po úspešnom Edite
        # bez opätovného načítania celej tabuľky z DB
        tree.item(self.selected[0], values=(
            vals[0], vals[1], status, opened_at,
            "" if closed_at is None else closed_at,
            position_text(incident_location),
            weather
        ))

        # update pocasia zlyhal
        if weather_updated is False:
            messagebox.showwarning("Weather", f"Case {case_id} updated, but the weather API is unavailable "
                                   "(weather snapshot was cleared)", parent=self.root)

    def delete(self):
        if not self.selected:
            return

        case_id, _created_by = self.selected
        if not messagebox.askyesno(
            "Confirm delete",
            "Do you really want to delete this case file?",
            parent=self.root,
        ):
            return

        try:
            case_files.delete_case_file(int(case_id))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
        else:
            self.selected = None

    def show_weather(self):
        if not self.selected:
            return

        try:
            weather = case_files.get_weather(self.selected[0])
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return

        if not weather:
            messagebox.showinfo("Weather", f"Case {self.selected[0]} has no weather snapshot", parent=self.root)
            return

        messagebox.showinfo(f"Weather for Case {self.selected[0]}", format_weather(weather), parent=self.root)

    # s vybranym operatorom (Report menu) len jeho pripady, inak vsetky
    def load(self):
        self.total = None
        try:
            created_by = self.operator_module.selected or None
            rows = case_files.list_case_files(created_by, ROW_LIMIT)
            self.total = case_files.count_case_files(created_by)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=self.root)
            return []
        return [tuple("" if value is None else value for value in row[:-2]) + (position_text(row[-2]), format_weather(row[-1])) for row in rows]
