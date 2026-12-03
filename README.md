# Infrastruktura zachranneho systemu

## Spustenie aplikácie

1. Vytvor virtuálne prostredie a nainštaluj závislosti:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Skopíruj `.env.example` na `.env` a vyplň prihlasovacie údaje k Oracle
3. Spusti GUI z koreňa repozitára: `python app.py`

## Vytvorenie databázy

Skripty sú v `database/`, spúšťajú sa cez **Run Script (F5)** v SQL Developeri alebo
v rozšírení *SQL Developer* pre VS Code (`oracle.sql-developer`), prípadne v SQLcl / SQL*Plus.

- **Čistá inštalácia:** `database/install.sql` - vytvorí typy, tabuľky, sekvencie,
  CHECK obmedzenia, telá objektov a PL/SQL balíky v správnom poradí.
- **Reinštalácia:** najprv `database/drop_all.sql` (zmaže všetky objekty projektu,
  neexistujúce preskočí), potom znova `install.sql`.

## Naplnenie dátami

- `python database/generator/generate_data.py` - zmaže dáta v tabuľkách a nahrá nové
  (počty sú konštanty na začiatku súboru). S `--dry-run` len vygeneruje a vypíše počty.

