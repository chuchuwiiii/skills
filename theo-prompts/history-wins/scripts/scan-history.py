#!/usr/bin/env python3
"""Summarize slow tool calls and resource problems from local agent sessions.

Reads Claude Code and Codex logs for the current repo and its worktrees.
Prints command names only, because full commands and output can hold secrets.
"""
import argparse
import json
import re
import statistics
import subprocess
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

SIGNALS = {
    "out of memory": re.compile(r"heap out of memory|out of memory|ENOMEM|Cannot allocate memory", re.IGNORECASE),
    "killed": re.compile(r"Killed: 9|exit code 137|SIGKILL", re.IGNORECASE),
    "timeout": re.compile(r"command timed out|timed out after|exit code 124", re.IGNORECASE),
    "disk full": re.compile(r"ENOSPC|no space left on device", re.IGNORECASE),
    "too many files": re.compile(r"EMFILE|too many open files", re.IGNORECASE),
}
# Commands whose second word says what they do: `git push`, `pnpm test`.
SUBCOMMANDS = {
    "git", "gh", "npm", "pnpm", "yarn", "bun", "npx", "bunx", "pnpx", "cargo", "go", "docker",
    "uv", "make", "turbo", "nx", "xcrun", "swift", "pod", "supabase", "vercel", "deno",
}
# Words that only prepare or wrap the real command.
SETUP = {
    "cd", "export", "set", "setopt", "source", "echo", "printf", "nvm", "fnm", "for", "do", "done",
    "if", "then", "else", "fi", "while", "until", "break", "exit", "true", "false", "test", "wait",
}
# Fast by themselves, so a slow call is about whatever ran beside them. They also
# print file contents, which can quote an error that never happened here.
LIGHT = {
    "cat", "sed", "grep", "rg", "head", "tail", "ls", "rm", "mkdir", "mv", "cp", "wc", "sort", "cut",
    "awk", "tr", "tee", "touch", "chmod", "ln", "pwd", "kill", "diff", "jq", "uniq", "xargs", "find", "sleep", "seq", "ps", "lsof", "date", "stat", "du",
}
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1(.*?)\n.*?^\s*\2\s*$", re.DOTALL | re.MULTILINE)
QUOTED = re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"", re.DOTALL)
WRAPPER = re.compile(r"^(?:\w+=\S*|time|nohup|env|sudo|do|then|else|if|while|until|!|timeout(?:\s+-\S+)*\s+\S+)(?:\s+|$)")
WAITS_FOR_USER = {"AskUserQuestion", "ExitPlanMode"}
RUN_WORDS = {"run", "exec", "dlx", "x"}
WORD = re.compile(r"^[A-Za-z][\w:.@/-]*$")
CODEX_CMD = re.compile(r'"?\bcmd"?\s*:\s*"((?:[^"\\]|\\.)*)"')


def repo_name():
    """Name of the main checkout, also when run from a linked worktree."""
    result = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        check=False, capture_output=True, text=True,
    )
    if result.returncode:
        return Path.cwd().name
    return Path(result.stdout.strip()).parent.name


def segment_name(segment):
    segment = segment.strip()
    while WRAPPER.match(segment):
        segment = WRAPPER.sub("", segment, count=1)
    words = segment.split()
    if not words:
        return None
    name = [words[0].rsplit("/", 1)[-1]]
    if name[0] in SETUP or not WORD.match(name[0]):
        return None
    if name[0] in SUBCOMMANDS:
        for word in words[1:3]:
            if not WORD.match(word):
                break
            name.append(word)
            if word not in RUN_WORDS:
                break
    return " ".join(name)


def command_name(command):
    """`cd app && CI=1 pnpm run test | tail` -> `pnpm run test`."""
    segments = re.split(r"&&|\|\||;|\n|\||\$\(", QUOTED.sub("_", HEREDOC.sub(r"\3", command)))
    names = [name for name in map(segment_name, segments) if name]
    heavy = [name for name in names if name not in LIGHT]
    if heavy:
        return heavy[0]
    if "sleep" in names:
        return "sleep"
    return names[0] if names else "shell (other)"


def text_of(value):
    return value if isinstance(value, str) else json.dumps(value)


def claude_events(entry):
    # Request logs repeat the same tool blocks, without timestamps.
    if entry.get("type") not in {"assistant", "user"}:
        return
    content = (entry.get("message") or {}).get("content")
    if not isinstance(content, list):
        return
    for block in content:
        if block.get("type") == "tool_use":
            is_shell = block["name"] == "Bash"
            name = command_name(block["input"].get("command", "")) if is_shell else block["name"]
            yield "start", block["id"], name, is_shell
        elif block.get("type") == "tool_result":
            yield "end", block["tool_use_id"], text_of(block.get("content", "")), None


def codex_events(entry):
    payload = entry.get("payload") or {}
    kind = str(payload.get("type"))
    if kind.endswith("_call") and payload.get("call_id"):
        match = CODEX_CMD.search(text_of(payload.get("input") or payload.get("arguments") or ""))
        name = command_name(json.loads(f'"{match[1]}"', strict=False)) if match else payload.get("name", kind)
        yield "start", payload["call_id"], name, bool(match)
    elif kind.endswith("_call_output"):
        yield "end", payload["call_id"], text_of(payload.get("output", "")), None


def belongs_to(cwd, repo):
    return any(part in (repo, f"{repo}.worktrees") for part in Path(cwd).parts)


def scan(path, repo, events, calls, signals, seen):
    """Add one session's calls. Returns True when the session is for this repo."""
    pending, matched = {}, None
    with path.open(errors="replace") as lines:
        for line in lines:
            if matched is None:
                if '"cwd"' not in line:
                    continue
            elif "tool_use" not in line and "tool_result" not in line and "_call" not in line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if matched is None:
                cwd = entry.get("cwd") or (entry.get("payload") or {}).get("cwd")
                if not cwd:
                    continue
                matched = belongs_to(cwd, repo)
                if not matched:
                    return False
            for kind, call_id, value, is_shell in events(entry):
                at = datetime.strptime(entry["timestamp"], "%Y-%m-%dT%H:%M:%S.%f%z")
                if kind == "start":
                    # Resumed and forked sessions copy earlier calls.
                    if call_id in seen:
                        continue
                    seen.add(call_id)
                    pending[call_id] = (at, value, is_shell)
                elif call_id in pending:
                    started, name, was_shell = pending.pop(call_id)
                    if name in WAITS_FOR_USER:
                        continue
                    calls[name].append(((at - started).total_seconds(), path))
                    if was_shell and name not in LIGHT:
                        for signal, pattern in SIGNALS.items():
                            if pattern.search(value):
                                signals[(signal, name)].append(path)
    return bool(matched)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=None, help="repo folder name (default: current repo)")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--top", type=int, default=20)
    args = parser.parse_args()
    repo = args.repo or repo_name()
    cutoff = time.time() - args.days * 86400

    calls, signals, seen, sessions = defaultdict(list), defaultdict(list), set(), []
    sources = [(Path.home() / ".claude/projects", claude_events), (Path.home() / ".codex/sessions", codex_events)]
    for root, events in sources:
        for path in root.rglob("*.jsonl"):
            if path.stat().st_mtime >= cutoff and scan(path, repo, events, calls, signals, seen):
                sessions.append(path)

    print(f"# {repo}: {len(sessions)} session files, last {args.days} days\n")
    if not calls:
        print("No tool calls found.")
        return
    print("## Time per command\n")
    print("Wall time, includes waiting for approval. Parallel calls each count in full.\n")
    print("| Command | Calls | Total min | Median s | Max s | Slowest session |")
    print("| --- | --- | --- | --- | --- | --- |")
    ranked = sorted(calls.items(), key=lambda item: -sum(seconds for seconds, _ in item[1]))
    for name, runs in ranked[: args.top]:
        times = [seconds for seconds, _ in runs]
        slowest = max(runs, key=lambda run: run[0])
        print(f"| {name} | {len(runs)} | {sum(times) / 60:.1f} | {statistics.median(times):.1f} | {slowest[0]:.0f} | {slowest[1]} |")
    print("\n## Resource signals\n")
    if not signals:
        print("None found.")
        return
    print("| Signal | Command | Hits | Latest session |")
    print("| --- | --- | --- | --- |")
    for (signal, name), paths in sorted(signals.items(), key=lambda item: -len(item[1]))[: args.top]:
        print(f"| {signal} | {name} | {len(paths)} | {max(paths, key=lambda path: path.stat().st_mtime)} |")


if __name__ == "__main__":
    main()
