import argparse
import asyncio
from datetime import datetime, timezone
from pathlib import Path

from app.core.database import AsyncSessionLocal
from app.core.seed import seed_initial_data


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _write_credentials_markdown(summary: dict, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat()
    credentials = summary.get("credentials", [])
    lines = [
        "# Seed Credentials",
        "",
        f"- Generated at: `{generated_at}`",
        f"- Seed run id: `{summary.get('run_id')}`",
        f"- Profile: `{summary.get('profile')}`",
        "",
        "| Label | Scope | Role | Email | Password |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in credentials:
        lines.append(
            f"| {item.get('label')} | {item.get('scope')} | {item.get('role')} | "
            f"{item.get('email')} | {item.get('password')} |"
        )
    lines.append("")
    output_path.write_text("\n".join(lines), encoding="utf-8")


def _write_summary_markdown(summary: dict, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Seed Run Summary",
        "",
        f"- Run id: `{summary.get('run_id')}`",
        f"- Profile: `{summary.get('profile')}`",
        f"- Platform users: `{summary.get('platform_users')}`",
        f"- Registry-only hotels: `{summary.get('registry_hotels')}`",
        "",
        "## Per Hotel Counts",
        "",
        "| Hotel | Users | Rooms | Guests | Incidents | Kiosks | Subscriptions | Invoices | Helpdesk | Audit Logs |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for slug, row in summary.get("hotels", {}).items():
        lines.append(
            f"| {row.get('tenant_name')} (`{slug}`) | {row.get('users')} | {row.get('rooms')} | "
            f"{row.get('guests')} | {row.get('incidents')} | {row.get('kiosks')} | "
            f"{row.get('subscriptions')} | {row.get('invoices')} | {row.get('helpdesk')} | {row.get('audit_logs')} |"
        )
    lines.append("")
    output_path.write_text("\n".join(lines), encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Seed HMS demo data")
    parser.add_argument("--profile", default=None, help="Seed profile override")
    parser.add_argument("--run-id", default=None, help="Deterministic run id")
    parser.add_argument(
        "--replace-target",
        dest="replace_target",
        action="store_true",
        help="Replace target seed dataset before seeding",
    )
    parser.add_argument(
        "--no-replace-target",
        dest="replace_target",
        action="store_false",
        help="Skip replace-target cleanup and append data",
    )
    parser.set_defaults(replace_target=None)
    parser.add_argument(
        "--write-credentials",
        action="store_true",
        help="Write docs/seeding/latest-credentials.md",
    )
    parser.add_argument(
        "--write-summary",
        action="store_true",
        help="Write docs/seeding/last-run-summary.md",
    )
    return parser


async def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    async with AsyncSessionLocal() as session:
        summary = await seed_initial_data(
            session,
            seed_profile=args.profile,
            run_id=args.run_id,
            replace_target=args.replace_target,
        )

    repo_root = _repo_root()
    if args.write_credentials:
        _write_credentials_markdown(summary, repo_root / "docs" / "seeding" / "latest-credentials.md")
    if args.write_summary:
        _write_summary_markdown(summary, repo_root / "docs" / "seeding" / "last-run-summary.md")


if __name__ == "__main__":
    asyncio.run(main())
