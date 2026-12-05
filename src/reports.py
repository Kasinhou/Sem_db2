import oracledb

import src.db as db


def rank_operators_by_calls(rank_limit):
    if rank_limit < 1:
        raise ValueError("rank_limit must be at least 1")

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.rank_operators_by_calls",
                oracledb.DB_TYPE_CURSOR,
                [rank_limit],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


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


def yearly_regional_call_load():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.yearly_regional_call_load",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def most_used_equipment():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.most_used_equipment",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def weather_analysis(analysis_type):
    report_functions = {
        "condition": "package_reports.weather_condition_distribution",
        "temperature": "package_reports.temperature_range_distribution",
        "wind": "package_reports.wind_range_distribution",
    }
    if analysis_type not in report_functions:
        raise ValueError("analysis_type must be condition, temperature, or wind")

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                report_functions[analysis_type],
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def operator_average_call_duration_last_month():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.operator_average_call_duration_last_month",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def longest_closed_cases():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.longest_closed_cases",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def top_units_by_calls_per_year():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.top_units_by_calls_per_year",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def call_status_distribution():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_reports.call_status_distribution",
                oracledb.DB_TYPE_CURSOR,
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()
