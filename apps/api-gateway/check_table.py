import sys
import os
sys.path.insert(0, '.')

# 设置密码环境变量
os.environ['DB_PASSWORD'] = '123456'

from app.db import get_db_connection

def check_table_structure():
    with get_db_connection() as conn:
        cur = conn.cursor()

        # 查询 employment_record_1 表结构
        print('=== employment_record_1 表结构 ===')
        cur.execute('''
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'employment_record_1'
            ORDER BY ordinal_position
        ''')

        columns = cur.fetchall()
        for col in columns:
            print(f'{col["column_name"]}: {col["data_type"]} (nullable: {col["is_nullable"]})')

        print('\n\n=== employment_record_2 表结构 ===')
        cur.execute('''
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'employment_record_2'
            ORDER BY ordinal_position
        ''')

        columns = cur.fetchall()
        for col in columns:
            print(f'{col["column_name"]}: {col["data_type"]} (nullable: {col["is_nullable"]})')

        cur.close()

if __name__ == '__main__':
    check_table_structure()
