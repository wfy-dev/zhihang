# algorithms/recommendation/similar-user/main.py
# 相似用户推荐引擎 — 本地验证入口
# 运行方式：python main.py
# 负责人：fky
# 创建时间:2026-5-24
from mock_data import MOCK_USERS, MOCK_BEHAVIORS, MOCK_JOBS, MOCK_EXPERIENCES
from user_similarity import get_top_k_similar
from collaborative_recommend import aggregate_recommendations


def main():
    target_user = MOCK_USERS[0]  # 张三 (user_id=101)
    k = 10

    print(f"目标用户：{target_user['real_name']} (ID={target_user['user_id']})")
    print(f"期望岗位：{target_user['desired_job']}，城市：{target_user['desired_city']}")
    print("=" * 60)

    # Step 1: Top-K 相似用户
    top_k = get_top_k_similar(target_user, MOCK_USERS, k=k)
    print(f"\nTop-{k} 相似用户：")
    for i, u in enumerate(top_k, 1):
        print(f"  {i}. {u['real_name']} (ID={u['user_id']}) "
              f"相似度={u['similarity']:.4f}  岗位={u['desired_job']}")

    # Step 2: 协同推荐
    recommendations = aggregate_recommendations(
        similar_users=top_k,
        behaviors=MOCK_BEHAVIORS,
        target_user_id=target_user["user_id"],
        mock_jobs=MOCK_JOBS,
        mock_experiences=MOCK_EXPERIENCES
    )

    print("\n协同推荐岗位：")
    if recommendations["jobs"]:
        for j in recommendations["jobs"]:
            print(f"  · {j['title']} @ {j['company']}（热度={j['heat']}）")
    else:
        print("  （无）")

    print("\n协同推荐面经：")
    if recommendations["experiences"]:
        for e in recommendations["experiences"]:
            print(f"  · {e['title']}（热度={e['heat']}）")
    else:
        print("  （无）")


if __name__ == "__main__":
    main()