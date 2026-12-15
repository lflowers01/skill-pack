#!/usr/bin/env python3
"""Cross-platform helper to append a well-formed row to a show-me-your-work TSV decision log.

Usage: python log.py <logfile> <phase> <decision> <why> <evidence> <result>
"""
import datetime
import os
import subprocess
import sys


def clean_cell(val: str) -> str:
    v = val.replace("\t", " ").replace("\n", " ").replace("\r", " ")
    if v and v[0] in ("=", "+", "-", "@", '"'):
        return "'" + v
    return v


def exclude_in_git(logfile: str) -> None:
    logdir = os.path.abspath(os.path.dirname(logfile) or ".")
    logname = os.path.basename(logfile)
    kwargs = {"cwd": logdir, "stdout": subprocess.PIPE, "stderr": subprocess.DEVNULL, "text": True}
    if os.name == "nt":
        kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
    try:
        r = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], **kwargs)
        if r.returncode != 0:
            return
        r_ls = subprocess.run(["git", "ls-files", "--error-unmatch", "--", logname], **kwargs)
        if r_ls.returncode == 0:
            return
        r_ig = subprocess.run(["git", "check-ignore", "-q", "--", logname], **kwargs)
        if r_ig.returncode == 0:
            return
        r_ex = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-path", "info/exclude"], **kwargs)
        r_pf = subprocess.run(["git", "rev-parse", "--show-prefix"], **kwargs)
        if r_ex.returncode == 0 and r_pf.returncode == 0:
            exclude_path = r_ex.stdout.strip()
            prefix = r_pf.stdout.strip()
            os.makedirs(os.path.dirname(exclude_path), exist_ok=True)
            with open(exclude_path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(f"/{prefix}{logname}\n")
    except OSError:
        pass


def append_atomic(logfile: str, payload: bytes) -> None:
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(logfile, flags, 0o644)
    try:
        n = os.write(fd, payload)
        if n != len(payload):
            raise IOError(f"short write: {n} of {len(payload)} bytes")
    finally:
        os.close(fd)


def main() -> int:
    if len(sys.argv) != 7:
        sys.stderr.write("usage: log.py <logfile> <phase> <decision> <why> <evidence> <result>\n")
        return 1
    logfile = sys.argv[1]
    cells = [clean_cell(a) for a in sys.argv[2:7]]
    logdir = os.path.dirname(logfile)
    if logdir and not os.path.isdir(logdir):
        os.makedirs(logdir, exist_ok=True)
    if not os.path.exists(logfile) or os.path.getsize(logfile) == 0:
        append_atomic(logfile, b"ts\tphase\tdecision\twhy\tevidence\tresult\n")
    exclude_in_git(logfile)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = "\t".join([ts] + cells) + "\n"
    append_atomic(logfile, row.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
