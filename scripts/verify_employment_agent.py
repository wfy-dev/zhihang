#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener


API_BASE = os.getenv("ZHIHANG_API_BASE", "http://127.0.0.1:8080/api")
ADMIN_BASE = os.getenv("ZHIHANG_ADMIN_BASE", "http://127.0.0.1:8090/api")
OPENER = build_opener(ProxyHandler({}))


def request_json(
    method: str,
    url: str,
    payload: dict[str, Any] | None = None,
    token: str | None = None,
) -> Any:
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with OPENER.open(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} failed with HTTP {exc.code}: {body}") from exc
    except URLError as exc:
        raise RuntimeError(f"{method} {url} failed: {exc.reason}") from exc


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def login_api(account: str, password: str) -> str:
    data = request_json("POST", f"{API_BASE}/auth/login", {"account": account, "password": password})
    token = data.get("access_token")
    expect(isinstance(token, str) and token, f"API login failed for {account}")
    return token


def login_admin(username: str, password: str) -> str:
    data = request_json("POST", f"{ADMIN_BASE}/auth/login", {"username": username, "password": password})
    token = data.get("data")
    expect(data.get("code") in (0, 200), f"Admin login returned code {data.get('code')}")
    expect(isinstance(token, str) and token, f"Admin login failed for {username}")
    return token


def verify_jobseeker_agent() -> dict[str, Any]:
    token = login_api("ui_jobseeker", "123456")
    data = request_json(
        "POST",
        f"{API_BASE}/employment-agent/jobseeker/chat",
        {
            "message": "我想找一份离家近的会计工作，最好在贵阳，薪资6k到9k，可以参加培训",
            "top_n": 5,
        },
        token,
    )
    jobs = data.get("recommended_jobs") or []
    policies = data.get("policies") or []
    profile = data.get("skill_profile") or {}
    expect(jobs, "Jobseeker agent returned no jobs")
    expect(policies, "Jobseeker agent returned no policies")
    expect(jobs[0].get("title") == "会计助理", f"Unexpected top job: {jobs[0].get('title')}")
    expect(int(jobs[0].get("match_score") or 0) >= 80, "Top job score is too low")
    expect(profile.get("source") == "platform_profile+public_data", "Public data profile was not activated")
    return {
        "top_job": jobs[0].get("title"),
        "top_score": jobs[0].get("match_score"),
        "policy_count": len(policies),
        "profile_source": profile.get("source"),
    }


def verify_hr_agent() -> dict[str, Any]:
    token = login_api("ui_hr", "123456")
    draft = request_json(
        "POST",
        f"{API_BASE}/employment-agent/hr/job-draft",
        {"message": "招聘会计一名，贵阳，本科，熟悉Excel、纳税申报和财务软件，薪资6k-9k"},
        token,
    )
    expect((draft.get("draft") or {}).get("title") == "会计", "HR job draft did not parse accounting role")
    candidates = request_json(
        "POST",
        f"{API_BASE}/employment-agent/hr/candidate-recommendations",
        {
            "job_draft": {
                "title": "会计助理",
                "category": "财务",
                "description": "负责账务处理、凭证整理和税务申报",
                "requirements": "本科，熟悉Excel、Office、财务软件、纳税申报",
                "salary_type": "month",
                "salary_min": 6000,
                "salary_max": 9000,
                "city": "贵阳",
                "experience_required": "1-3年",
                "education_required": "本科",
                "status": "published",
            },
            "top_n": 5,
        },
        token,
    )
    candidate_items = candidates.get("candidates") or []
    profile = candidates.get("company_profile") or {}
    expect(candidate_items, "HR candidate recommendation returned no candidates")
    expect(profile.get("company_name") == "黔才智聘服务有限公司", "HR demo company profile is not bound")
    expect(int(profile.get("active_jobs") or 0) >= 9, "HR demo company jobs were not seeded")
    return {
        "draft_title": (draft.get("draft") or {}).get("title"),
        "candidate_count": len(candidate_items),
        "top_candidate_score": candidate_items[0].get("match_score"),
        "company": profile.get("company_name"),
    }


def verify_admin_overview() -> dict[str, Any]:
    token = login_admin("admin", "admin123")
    data = request_json("GET", f"{ADMIN_BASE}/admin/employment-agent/overview", token=token)
    expect(data.get("code") in (0, 200), f"Admin overview returned code {data.get('code')}")
    overview = data.get("data") or {}
    summary = overview.get("publicDataSummary") or {}
    expect(int(summary.get("record1Total") or 0) >= 10000, "Record1 total is below expected public dataset size")
    expect(int(summary.get("record2Total") or 0) >= 10000, "Record2 total is below expected public dataset size")
    expect(int(summary.get("enabledPolicyRules") or 0) >= 5, "Policy rule seed is incomplete")
    return {
        "record1_total": summary.get("record1Total"),
        "record2_total": summary.get("record2Total"),
        "policy_rules": summary.get("enabledPolicyRules"),
        "approved_claims": summary.get("approvedClaims"),
    }


def main() -> int:
    try:
        health = request_json("GET", f"{API_BASE}/health")
        expect(health.get("status") == "ok", "API health check failed")
        summary = {
            "api_health": health,
            "jobseeker_agent": verify_jobseeker_agent(),
            "hr_agent": verify_hr_agent(),
            "admin_overview": verify_admin_overview(),
        }
    except Exception as exc:
        print(f"[employment-agent] verification failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
