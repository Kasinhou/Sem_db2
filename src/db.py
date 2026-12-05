# Pripojenie na Oracle databazu.

import os
from pathlib import Path

import oracledb
from dotenv import load_dotenv

# .env je v o uroven vyssie ako /src
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# CLOB stlpce sa nacitaju rovno ako str v jednej davke
# (inak sa kazdy CLOB cita samostatnym dotazom na server - pri tisicoch riadkov velmi pomale)
oracledb.defaults.fetch_lobs = False

# Vytvori a vrati nove spojenie na Oracle databazu
def get_connection():
    user = os.getenv("ORACLE_USER")
    password = os.getenv("ORACLE_PASSWORD")
    dsn = os.getenv("ORACLE_DSN")

    missing = [name for name, value in (
        ("ORACLE_USER", user),
        ("ORACLE_PASSWORD", password),
        ("ORACLE_DSN", dsn),
    ) if not value]
    if missing:
        raise RuntimeError(
            "Chybaju hodnoty v .env: " + ", ".join(missing)
        )

    return oracledb.connect(user=user, password=password, dsn=dsn)


# bytes -> docasny BLOB pre parameter procedury (bytes sa do BLOB parametra nedaju poslat priamo)
# None -> prazdna BLOB premenna, PL/SQL dostane null (holy None by islo ako varchar2)
def make_blob(cur, data):
    if data is None:
        return cur.var(oracledb.DB_TYPE_BLOB)
    blob = cur.connection.createlob(oracledb.DB_TYPE_BLOB)
    blob.write(data)
    return blob


# zavola PL/SQL funkciu, ktora vracia BLOB, a vrati jeho obsah ako bytes (None ak je null)
def call_blob_function(function_name, params):
    with get_connection() as conn:
        with conn.cursor() as cur:
            blob = cur.callfunc(function_name, oracledb.DB_TYPE_BLOB, params)
            return blob.read() if blob is not None else None


def test_connection():
    # Skuska pripojenia na db
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT USER, SYSTIMESTAMP FROM DUAL")
            return cur.fetchone()


if __name__ == "__main__":
    try:
        db_user, server_time = test_connection()
        print("Pripojenie OK.")
        print(f"Prihlaseny pouzivatel: {db_user}")
        print(f"Cas servera: {server_time}")
    except Exception as exc:
        print("Pripojenie ZLYHALO:")
        print(f"  {type(exc).__name__}: {exc}")


            
