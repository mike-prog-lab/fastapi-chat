#!/usr/bin/env python3
import subprocess
import sys
from subprocess import CompletedProcess


def check_local_uv() -> bool:
    uv_res: CompletedProcess = subprocess.run(
        ["uv", "--version"],
        capture_output=True,
        text=True,
    )

    return uv_res.returncode == 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ./scripts/init.py [local|prod]")
        exit(1)

    deploy_env = sys.argv[1]

    if not check_local_uv():
        print(
            "Please install uv: https://docs.astral.sh/uv/getting-started/installation/"
        )
        exit(1)

    if deploy_env == "local":
        res: CompletedProcess = subprocess.run(
            ["uv", "sync", "--all-groups"],
            capture_output=True,
            text=True,
        )

        if res.returncode != 0:
            print("Failed to sync dependencies")
            res.stderr and print(res.stderr)
            exit(res.returncode)

        print("Synced dependencies")

        subprocess.run(["pre-commit", "install", "--install-hooks"])
        exit(0)

    if deploy_env == "prod":
        subprocess.run(["uv", "sync", "--no-dev"])
        exit(0)

    print("Usage: ./scripts/init.py [local|prod]")
    exit(1)
