from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.artifact_writer import artifact_env_for_module
from src.module_registry import MODULES, build_launch_command, get_module, missing_env_keys, module_url, parse_env_file

RUNTIME_DIR = ROOT / ".runtime"
PROCESSES_FILE = RUNTIME_DIR / "modules.json"


def load_processes() -> dict:
    if not PROCESSES_FILE.exists():
        return {}
    try:
        return json.loads(PROCESSES_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_processes(data: dict) -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSES_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def merged_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update({k: v for k, v in parse_env_file(ROOT / ".env").items() if v})
    return env


def list_modules() -> None:
    for module in MODULES:
        missing = missing_env_keys(module)
        status = "ready" if not missing else f"missing: {', '.join(missing)}"
        print(f"{module.slug:34} port={module.default_port} {status}")
        print(f"  {module.purpose}")


def print_command(slug: str, port: int | None) -> None:
    module = get_module(slug)
    print(build_launch_command(module, port=port))


def start_module(slug: str, port: int | None, allow_missing_keys: bool = False) -> None:
    module = get_module(slug)
    selected_port = port or module.default_port
    missing = missing_env_keys(module)
    if missing and not allow_missing_keys:
        print(f"Cannot start {module.slug}: missing env keys: {', '.join(missing)}", file=sys.stderr)
        print(f"Add them to {ROOT / '.env'} or pass --allow-missing-keys for UI-only smoke tests.", file=sys.stderr)
        raise SystemExit(2)

    command = build_launch_command(module, port=selected_port)
    process_env = merged_env()
    process_env.update(artifact_env_for_module(module.slug, root=ROOT))
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    log_path = RUNTIME_DIR / f"{module.slug}.log"
    log_file = log_path.open("ab")
    process = subprocess.Popen(
        ["bash", "-lc", command],
        cwd=str(ROOT),
        env=process_env,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )
    processes = load_processes()
    processes[module.slug] = {
        "pid": process.pid,
        "port": selected_port,
        "url": module_url(module, selected_port),
        "log": str(log_path),
        "command": command,
        "artifacts_dir": artifact_env_for_module(module.slug, root=ROOT)["OAIS_MODULE_ARTIFACTS_DIR"],
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    save_processes(processes)
    print(f"Started {module.title}")
    print(f"PID: {process.pid}")
    print(f"URL: {module_url(module, selected_port)}")
    print(f"Log: {log_path}")


def status() -> None:
    processes = load_processes()
    if not processes:
        print("No module processes recorded.")
        return
    for slug, info in processes.items():
        print(f"{slug}: pid={info.get('pid')} url={info.get('url')} log={info.get('log')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch selected Hands-On-AI-Engineering modules for Obsidian AI Studio")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list")
    sub.add_parser("status")

    p_print = sub.add_parser("print-command")
    p_print.add_argument("slug")
    p_print.add_argument("--port", type=int)

    p_start = sub.add_parser("start")
    p_start.add_argument("slug")
    p_start.add_argument("--port", type=int)
    p_start.add_argument("--allow-missing-keys", action="store_true")

    args = parser.parse_args()
    if args.cmd == "list":
        list_modules()
    elif args.cmd == "status":
        status()
    elif args.cmd == "print-command":
        print_command(args.slug, args.port)
    elif args.cmd == "start":
        start_module(args.slug, args.port, args.allow_missing_keys)


if __name__ == "__main__":
    main()
