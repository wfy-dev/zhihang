from __future__ import annotations

import os
from datetime import date, datetime
from pathlib import Path
from typing import Any

import psycopg
from openpyxl import load_workbook


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "人工智能创业大赛-就业数据+关联文件数据明细"
SCHEMA_PATH = PROJECT_ROOT / "scripts/db/postgresql/007_create_employment_public_data_tables.sql"
RECORD1_PATH = DATA_DIR / "就业表1.xlsx"
RECORD2_PATH = DATA_DIR / "就业人员信息2.xlsx"


def _db_connect() -> psycopg.Connection:
    user = os.getenv("DB_USER") or os.getenv("USER") or "zhihang"
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "zhihang"),
        user=user,
        password=os.getenv("DB_PASSWORD", ""),
    )


def _clean(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


def _text(value: Any) -> str | None:
    value = _clean(value)
    if value is None:
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _int(value: Any) -> int | None:
    value = _clean(value)
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _date(value: Any) -> date | None:
    value = _clean(value)
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        return None


def _rows(path: Path) -> list[tuple[Any, ...]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    return [tuple(row) for row in sheet.iter_rows(min_row=2, values_only=True)]


def ensure_schema(conn: psycopg.Connection) -> None:
    conn.execute(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()


def import_record1(conn: psycopg.Connection) -> int:
    sql = """
        INSERT INTO employment_record_1 (
            id, name, idcard_number, phone, labour_force_flag, employed_flag,
            employment_way, employment_company_name, employment_address,
            education_degree, flexible_employment_way, quit_labour_market_reason,
            unemployed_reason, willingness_to_train_flag, updated_at
        )
        VALUES (
            %(id)s, %(name)s, %(idcard_number)s, %(phone)s, %(labour_force_flag)s,
            %(employed_flag)s, %(employment_way)s, %(employment_company_name)s,
            %(employment_address)s, %(education_degree)s, %(flexible_employment_way)s,
            %(quit_labour_market_reason)s, %(unemployed_reason)s,
            %(willingness_to_train_flag)s, CURRENT_TIMESTAMP
        )
        ON CONFLICT (id) DO UPDATE SET
            name = EXCLUDED.name,
            idcard_number = EXCLUDED.idcard_number,
            phone = EXCLUDED.phone,
            labour_force_flag = EXCLUDED.labour_force_flag,
            employed_flag = EXCLUDED.employed_flag,
            employment_way = EXCLUDED.employment_way,
            employment_company_name = EXCLUDED.employment_company_name,
            employment_address = EXCLUDED.employment_address,
            education_degree = EXCLUDED.education_degree,
            flexible_employment_way = EXCLUDED.flexible_employment_way,
            quit_labour_market_reason = EXCLUDED.quit_labour_market_reason,
            unemployed_reason = EXCLUDED.unemployed_reason,
            willingness_to_train_flag = EXCLUDED.willingness_to_train_flag,
            updated_at = CURRENT_TIMESTAMP
    """
    payload = []
    for row in _rows(RECORD1_PATH):
        payload.append(
            {
                "id": _int(row[0]),
                "name": _text(row[1]),
                "idcard_number": _text(row[2]),
                "phone": _text(row[3]),
                "labour_force_flag": _text(row[4]),
                "employed_flag": _text(row[5]),
                "employment_way": _text(row[6]),
                "employment_company_name": _text(row[7]),
                "employment_address": _text(row[8]),
                "education_degree": _text(row[9]),
                "flexible_employment_way": _text(row[10]),
                "quit_labour_market_reason": _text(row[11]),
                "unemployed_reason": _text(row[12]),
                "willingness_to_train_flag": _text(row[13]),
            }
        )
    with conn.cursor() as cur:
        cur.executemany(sql, payload)
    conn.commit()
    return len(payload)


def import_record2(conn: psycopg.Connection) -> int:
    sql = """
        INSERT INTO employment_record_2 (
            id, name, certificate_type, id_card, gender, edu_degree, edu_school,
            edu_subject, graduation_date, labour_is, colleges_is,
            urban_hard_obt_empt_is, djsy_is, insure_is, insitutions_accepted,
            insitutions, insitutions_date, special_skill, obt_empt_service,
            obt_empt_status, obt_empt_company, obt_empt_way, desire_empt_way,
            desire_category, desire_job_type, desire_salary, updated_at
        )
        VALUES (
            %(id)s, %(name)s, %(certificate_type)s, %(id_card)s, %(gender)s,
            %(edu_degree)s, %(edu_school)s, %(edu_subject)s, %(graduation_date)s,
            %(labour_is)s, %(colleges_is)s, %(urban_hard_obt_empt_is)s,
            %(djsy_is)s, %(insure_is)s, %(insitutions_accepted)s, %(insitutions)s,
            %(insitutions_date)s, %(special_skill)s, %(obt_empt_service)s,
            %(obt_empt_status)s, %(obt_empt_company)s, %(obt_empt_way)s,
            %(desire_empt_way)s, %(desire_category)s, %(desire_job_type)s,
            %(desire_salary)s, CURRENT_TIMESTAMP
        )
        ON CONFLICT (id) DO UPDATE SET
            name = EXCLUDED.name,
            certificate_type = EXCLUDED.certificate_type,
            id_card = EXCLUDED.id_card,
            gender = EXCLUDED.gender,
            edu_degree = EXCLUDED.edu_degree,
            edu_school = EXCLUDED.edu_school,
            edu_subject = EXCLUDED.edu_subject,
            graduation_date = EXCLUDED.graduation_date,
            labour_is = EXCLUDED.labour_is,
            colleges_is = EXCLUDED.colleges_is,
            urban_hard_obt_empt_is = EXCLUDED.urban_hard_obt_empt_is,
            djsy_is = EXCLUDED.djsy_is,
            insure_is = EXCLUDED.insure_is,
            insitutions_accepted = EXCLUDED.insitutions_accepted,
            insitutions = EXCLUDED.insitutions,
            insitutions_date = EXCLUDED.insitutions_date,
            special_skill = EXCLUDED.special_skill,
            obt_empt_service = EXCLUDED.obt_empt_service,
            obt_empt_status = EXCLUDED.obt_empt_status,
            obt_empt_company = EXCLUDED.obt_empt_company,
            obt_empt_way = EXCLUDED.obt_empt_way,
            desire_empt_way = EXCLUDED.desire_empt_way,
            desire_category = EXCLUDED.desire_category,
            desire_job_type = EXCLUDED.desire_job_type,
            desire_salary = EXCLUDED.desire_salary,
            updated_at = CURRENT_TIMESTAMP
    """
    payload = []
    for index, row in enumerate(_rows(RECORD2_PATH), start=1):
        payload.append(
            {
                "id": index,
                "name": _text(row[0]),
                "certificate_type": _int(row[1]),
                "id_card": _text(row[2]),
                "gender": _int(row[3]),
                "edu_degree": _text(row[4]),
                "edu_school": _text(row[5]),
                "edu_subject": _text(row[6]),
                "graduation_date": _date(row[7]),
                "labour_is": _int(row[8]),
                "colleges_is": _int(row[9]),
                "urban_hard_obt_empt_is": _int(row[10]),
                "djsy_is": _int(row[11]),
                "insure_is": _int(row[12]),
                "insitutions_accepted": _int(row[13]),
                "insitutions": _text(row[14]),
                "insitutions_date": _date(row[15]),
                "special_skill": _text(row[16]),
                "obt_empt_service": _text(row[17]),
                "obt_empt_status": _int(row[18]),
                "obt_empt_company": _text(row[19]),
                "obt_empt_way": _int(row[20]),
                "desire_empt_way": _int(row[21]),
                "desire_category": _int(row[22]),
                "desire_job_type": _int(row[23]),
                "desire_salary": _int(row[24]),
            }
        )
    with conn.cursor() as cur:
        cur.executemany(sql, payload)
    conn.commit()
    return len(payload)


def main() -> None:
    missing = [str(path) for path in (SCHEMA_PATH, RECORD1_PATH, RECORD2_PATH) if not path.exists()]
    if missing:
        raise FileNotFoundError("missing required files: " + ", ".join(missing))

    with _db_connect() as conn:
        ensure_schema(conn)
        record1_count = import_record1(conn)
        record2_count = import_record2(conn)
        print(f"imported employment_record_1 rows: {record1_count}")
        print(f"imported employment_record_2 rows: {record2_count}")


if __name__ == "__main__":
    main()
