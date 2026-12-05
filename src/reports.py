import oracledb

import src.db as db


# months = None -> vsetky hovory
def rank_operators_by_calls(rank_limit=10, months=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.rank_operators_by_calls",
                oracledb.DB_TYPE_CURSOR,
                [rank_limit, months],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# system_group_id = None -> vsetky skupiny
def unit_fault_summary(system_group_id=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.unit_fault_summary",
                oracledb.DB_TYPE_CURSOR,
                [system_group_id],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# year = None -> vsetky roky
def yearly_regional_call_load(year=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.yearly_regional_call_load",
                oracledb.DB_TYPE_CURSOR,
                [year],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# unit_type = None -> vsetky typy jednotiek
def most_used_equipment(unit_type=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.most_used_equipment",
                oracledb.DB_TYPE_CURSOR,
                [unit_type],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# weather_type = CONDITION / TEMPERATURE / WIND, step = sirka intervalu
def weather_distribution(weather_type, step=10):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.weather_distribution",
                oracledb.DB_TYPE_CURSOR,
                [weather_type, step],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def operator_average_call_duration(months=1):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.operator_average_call_duration",
                oracledb.DB_TYPE_CURSOR,
                [months],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def longest_closed_cases(top=10):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.longest_closed_cases",
                oracledb.DB_TYPE_CURSOR,
                [top],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# year = None -> vsetky roky
def top_units_per_year(top=5, year=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.top_units_per_year",
                oracledb.DB_TYPE_CURSOR,
                [top, year],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# months = None -> vsetky hovory
def call_status_distribution(months=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.call_status_distribution",
                oracledb.DB_TYPE_CURSOR,
                [months],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# unit_type = None -> vsetky typy jednotiek
def nearest_units(cases=10, top=3, unit_type=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.nearest_units",
                oracledb.DB_TYPE_CURSOR,
                [cases, top, unit_type],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# group_by = "MONTH" alebo "DAY"
def calls_per_period(months=12, group_by="MONTH"):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.calls_per_period",
                oracledb.DB_TYPE_CURSOR,
                [months, group_by],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


# months = None -> vsetky hovory
def busiest_hours(months=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.busiest_hours",
                oracledb.DB_TYPE_CURSOR,
                [months],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def case_summary(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.case_summary",
                oracledb.DB_TYPE_CURSOR,
                [case_id],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def file_statistics():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.file_statistics",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()
