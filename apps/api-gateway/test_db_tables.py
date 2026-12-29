"""检查数据库表和简历保存功能"""
import os
from app.db import get_db_connection

def check_tables():
    """检查必要的表是否存在"""
    print("=" * 60)
    print("检查数据库表结构")
    print("=" * 60)

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # 检查 resumes 表
                cur.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables
                        WHERE table_name = 'resumes'
                    );
                """)
                resumes_exists = cur.fetchone()["exists"]
                print(f"✅ resumes 表存在: {resumes_exists}")

                if not resumes_exists:
                    print("❌ 错误: resumes 表不存在！")
                    return False

                # 检查 resume_parsed 表
                cur.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables
                        WHERE table_name = 'resume_parsed'
                    );
                """)
                parsed_exists = cur.fetchone()["exists"]
                print(f"✅ resume_parsed 表存在: {parsed_exists}")

                if not parsed_exists:
                    print("❌ 错误: resume_parsed 表不存在！")
                    return False

                # 检查 resumes 表结构
                cur.execute("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name = 'resumes'
                    ORDER BY ordinal_position;
                """)
                columns = cur.fetchall()
                print("\n📋 resumes 表结构:")
                for col in columns:
                    nullable = "NULL" if col["is_nullable"] == "YES" else "NOT NULL"
                    print(f"  - {col['column_name']}: {col['data_type']} ({nullable})")

                # 检查 users 表
                cur.execute("""
                    SELECT user_id, username, role_type, status
                    FROM users
                    LIMIT 3;
                """)
                users = cur.fetchall()
                print(f"\n👤 示例用户数据:")
                for user in users:
                    print(f"  - user_id={user['user_id']}, username={user['username']}, role={user['role_type']}, status={user['status']}")

                print("\n" + "=" * 60)
                print("✅ 数据库表结构检查通过")
                print("=" * 60)
                return True

    except Exception as e:
        print(f"\n❌ 数据库检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    check_tables()
