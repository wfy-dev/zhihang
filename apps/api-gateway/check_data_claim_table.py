import sys
import os

# 设置数据库密码
os.environ['DB_PASSWORD'] = '123456'

sys.path.insert(0, '.')

from app.db import get_db_connection

def check_table():
    try:
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'data_claim_record'
                )
            """)
            exists = cur.fetchone()[0]
            
            if exists:
                print('OK data_claim_record table exists')
                cur.execute("""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = 'data_claim_record'
                    ORDER BY ordinal_position
                """)
                columns = cur.fetchall()
                print('\nTable structure:')
                for col in columns:
                    print(f"  - {col['column_name']}: {col['data_type']}")
            else:
                print('ERROR data_claim_record table does NOT exist')
                print('\nNeed to run migration script:')
                print('psql -h 127.0.0.1 -U postgres -d zhihang -f db_migrations/001_create_data_claim_table.sql')
            
            cur.close()
    except Exception as e:
        error_msg = repr(e)
        print(f'ERROR: {type(e).__name__}: {error_msg}')

if __name__ == '__main__':
    check_table()
