#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from typing import Any
from urllib import error, request


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: dict[str, Any]


class ApiClient:
    def __init__(self, base_url: str, timeout_seconds: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def request(
        self,
        method: str,
        path: str,
        *,
        token: str | None = None,
        payload: dict[str, Any] | None = None,
        expected_statuses: tuple[int, ...] = (200,),
    ) -> tuple[bool, dict[str, Any]]:
        body_bytes: bytes | None = None
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if payload is not None:
            body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        req = request.Request(
            f"{self.base_url}{path}",
            data=body_bytes,
            headers=headers,
            method=method,
        )
        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as resp:
                status_code = resp.getcode()
                body_text = resp.read().decode("utf-8")
        except error.HTTPError as exc:
            status_code = exc.code
            body_text = exc.read().decode("utf-8", errors="ignore")
        except Exception as exc:  # noqa: BLE001
            return False, {"error": str(exc), "method": method, "path": path}

        if status_code not in expected_statuses:
            return False, {
                "error": f"Unexpected status {status_code}",
                "method": method,
                "path": path,
                "body": body_text[:500],
            }

        try:
            data = json.loads(body_text) if body_text else {}
        except Exception:  # noqa: BLE001
            data = {"raw": body_text}

        return True, {"status": status_code, "data": data}


def _append_check(
    checks: list[CheckResult],
    name: str,
    ok: bool,
    detail: dict[str, Any],
) -> None:
    checks.append(CheckResult(name=name, ok=ok, detail=detail))


def _run_jobseeker_flow(
    client: ApiClient,
    checks: list[CheckResult],
    *,
    account: str,
    password: str,
    target_job_title: str,
) -> None:
    ok, detail = client.request(
        "POST",
        "/auth/login",
        payload={"account": account, "password": password},
    )
    _append_check(checks, "jobseeker_login", ok, detail)
    token = detail.get("data", {}).get("access_token") if ok else None
    if not token:
        return

    ok, detail = client.request("GET", "/auth/me", token=token)
    ok = ok and detail.get("data", {}).get("role_type") == "job_seeker"
    _append_check(checks, "jobseeker_auth_me", ok, detail)

    ok, detail = client.request("GET", "/dashboard/jobseeker", token=token)
    _append_check(checks, "jobseeker_dashboard", ok, detail)

    ok, detail = client.request("GET", "/jobs?page=1&page_size=5", token=token)
    _append_check(checks, "jobseeker_jobs_list", ok, detail)

    ok, detail = client.request("GET", "/applications/my?page=1&page_size=5", token=token)
    _append_check(checks, "jobseeker_applications_my", ok, detail)

    ok, detail = client.request("GET", "/todos?page=1&page_size=5", token=token)
    _append_check(checks, "jobseeker_todos_list", ok, detail)

    ok, detail = client.request(
        "POST",
        "/interview-exp/recommend",
        token=token,
        payload={"target_job_title": target_job_title, "top_n": 5},
    )
    _append_check(checks, "jobseeker_interview_exp_recommend", ok, detail)

    temp_todo_title = f"[api-smoke] jobseeker todo {int(time.time())}"
    ok, detail = client.request(
        "POST",
        "/todos",
        token=token,
        payload={
            "title": temp_todo_title,
            "description": "api smoke test",
            "priority": "low",
        },
        expected_statuses=(201,),
    )
    _append_check(checks, "jobseeker_create_todo", ok, detail)
    todo_id = detail.get("data", {}).get("todo_id") if ok else None
    if not todo_id:
        return

    ok, detail = client.request(
        "PATCH",
        f"/todos/{todo_id}/status",
        token=token,
        payload={"status": "completed"},
    )
    _append_check(checks, "jobseeker_complete_todo", ok, detail)

    ok, detail = client.request(
        "PATCH",
        f"/todos/{todo_id}/status",
        token=token,
        payload={"status": "cancelled"},
    )
    _append_check(checks, "jobseeker_cancel_todo", ok, detail)


def _run_hr_flow(
    client: ApiClient,
    checks: list[CheckResult],
    *,
    account: str,
    password: str,
) -> None:
    ok, detail = client.request(
        "POST",
        "/auth/login",
        payload={"account": account, "password": password},
    )
    _append_check(checks, "hr_login", ok, detail)
    token = detail.get("data", {}).get("access_token") if ok else None
    if not token:
        return

    ok, detail = client.request("GET", "/auth/me", token=token)
    ok = ok and detail.get("data", {}).get("role_type") == "hr"
    _append_check(checks, "hr_auth_me", ok, detail)

    ok, detail = client.request("GET", "/dashboard/hr", token=token)
    _append_check(checks, "hr_dashboard", ok, detail)

    ok, detail = client.request("GET", "/jobs?mine=true&page=1&page_size=5", token=token)
    _append_check(checks, "hr_jobs_mine_list", ok, detail)

    ok, detail = client.request("GET", "/applications?page=1&page_size=5", token=token)
    _append_check(checks, "hr_applications_list", ok, detail)

    ok, detail = client.request("GET", "/todos?page=1&page_size=5", token=token)
    _append_check(checks, "hr_todos_list", ok, detail)

    temp_todo_title = f"[api-smoke] hr todo {int(time.time())}"
    ok, detail = client.request(
        "POST",
        "/todos",
        token=token,
        payload={
            "title": temp_todo_title,
            "description": "api smoke test",
            "priority": "low",
        },
        expected_statuses=(201,),
    )
    _append_check(checks, "hr_create_todo", ok, detail)
    todo_id = detail.get("data", {}).get("todo_id") if ok else None
    if not todo_id:
        return

    ok, detail = client.request(
        "PATCH",
        f"/todos/{todo_id}/status",
        token=token,
        payload={"status": "completed"},
    )
    _append_check(checks, "hr_complete_todo", ok, detail)

    ok, detail = client.request(
        "PATCH",
        f"/todos/{todo_id}/status",
        token=token,
        payload={"status": "cancelled"},
    )
    _append_check(checks, "hr_cancel_todo", ok, detail)


def _resolve_secret(
    cli_value: str | None,
    env_key: str,
    *,
    required: bool = True,
) -> str:
    if cli_value:
        return cli_value
    env_value = os.getenv(env_key, "").strip()
    if env_value:
        return env_value
    if required:
        raise ValueError(f"Missing required credential: {env_key}")
    return ""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run reusable API smoke tests for jobseeker + HR flows.")
    parser.add_argument(
        "--base-url",
        default=os.getenv("API_BASE_URL", "http://127.0.0.1:8080/api"),
        help="API base url, default from API_BASE_URL.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=float(os.getenv("API_SMOKE_TIMEOUT_SECONDS", "20")),
        help="HTTP timeout for each request.",
    )
    parser.add_argument("--jobseeker-account", default=os.getenv("JOBSEEKER_ACCOUNT"))
    parser.add_argument("--jobseeker-password", default=os.getenv("JOBSEEKER_PASSWORD"))
    parser.add_argument("--hr-account", default=os.getenv("HR_ACCOUNT"))
    parser.add_argument("--hr-password", default=os.getenv("HR_PASSWORD"))
    parser.add_argument(
        "--target-job-title",
        default=os.getenv("JOBSEEKER_TARGET_JOB_TITLE", "前端开发工程师"),
        help="Target job title used by interview experience recommendation check.",
    )
    parser.add_argument(
        "--json-only",
        action="store_true",
        help="Print JSON summary only.",
    )
    return parser


def main() -> int:
    args = _build_parser().parse_args()

    try:
        jobseeker_account = _resolve_secret(args.jobseeker_account, "JOBSEEKER_ACCOUNT")
        jobseeker_password = _resolve_secret(args.jobseeker_password, "JOBSEEKER_PASSWORD")
        hr_account = _resolve_secret(args.hr_account, "HR_ACCOUNT")
        hr_password = _resolve_secret(args.hr_password, "HR_PASSWORD")
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    client = ApiClient(base_url=args.base_url, timeout_seconds=args.timeout_seconds)
    checks: list[CheckResult] = []

    _run_jobseeker_flow(
        client,
        checks,
        account=jobseeker_account,
        password=jobseeker_password,
        target_job_title=args.target_job_title,
    )
    _run_hr_flow(
        client,
        checks,
        account=hr_account,
        password=hr_password,
    )

    failed_checks = [check for check in checks if not check.ok]
    summary = {
        "total": len(checks),
        "passed": len(checks) - len(failed_checks),
        "failed": len(failed_checks),
        "failed_checks": [
            {
                "name": check.name,
                "detail": check.detail,
            }
            for check in failed_checks
        ],
    }

    if args.json_only:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"API smoke summary: total={summary['total']} passed={summary['passed']} failed={summary['failed']}")
        if failed_checks:
            print(json.dumps(summary, ensure_ascii=False, indent=2))

    return 1 if failed_checks else 0


if __name__ == "__main__":
    raise SystemExit(main())
