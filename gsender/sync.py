#!/usr/bin/env python3
"""Merge tracked gSender settings and macros into the live gSender config.

state   filter: gSender state file on stdin, merged on stdout
macros  filter: .sender_rc on stdin, merged on stdout
pull    copy tracked settings and macros from gSender into the repo

The filters are run by chezmoi modify_ scripts (dotfiles repo). They pass the
input through unchanged if it is empty or gSender is running, because gSender
would overwrite the change.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS = HERE / "settings.json"
MACROS = HERE / "macros.json"
GRBL = HERE.parent / "grblhal/SRcnc-flexihal/settings.txt"
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
LIVE = Path(os.environ.get("GSENDER_STATE", CONFIG / "gSender/gsender-0.5.6.json"))
RC = Path(os.environ.get("GSENDER_RC", Path.home() / ".sender_rc"))
PROFILE = "workspace.machineProfile"
MISSING = "<missing>"


def load(path):
    return json.loads(path.read_text())


def save(path, data, indent):
    path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n")


def get(state, dotted):
    for key in dotted.split("."):
        if not isinstance(state, dict) or key not in state:
            return MISSING
        state = state[key]
    return state


def put(state, dotted, value):
    *parents, last = dotted.split(".")
    for key in parents:
        state = state.setdefault(key, {})
    state[last] = value


def wanted_settings():
    """Tracked settings, plus machine defaults from the grblHAL settings."""
    wanted = load(SETTINGS)
    eeprom = dict(re.findall(r"^(\$\d+)=(\S+)", GRBL.read_text(), re.MULTILINE))
    if not eeprom:
        sys.exit(f"no settings found in {GRBL}")
    for table in ("eepromSettings", "grblHALeepromSettings"):
        for key, value in eeprom.items():
            wanted[f"{PROFILE}.{table}.{key}"] = value
    return wanted


def merge_state(live):
    for key, value in wanted_settings().items():
        put(live["state"], key, value)


def merge_macros(rc):
    """Update macros by name, add missing ones, keep all others."""
    macros = rc.setdefault("macros", [])
    by_name = {m["name"]: m for m in macros}
    for macro in load(MACROS):
        if macro["name"] in by_name:
            for key in ("content", "description"):
                by_name[macro["name"]][key] = macro[key]
        else:
            columns = [m.get("column") for m in macros]
            column = min(("column1", "column2"), key=columns.count)
            macros.append(
                {**macro, "column": column, "rowIndex": columns.count(column)}
            )


def running():
    return (
        subprocess.run(
            ["pgrep", "-x", "gsender"], capture_output=True, check=False
        ).returncode
        == 0
    )


def filter_stdin(merge):
    text = sys.stdin.read()
    if text.strip():
        if running():
            print("gSender is running, its config is left unchanged", file=sys.stderr)
        else:
            data = json.loads(text)
            merge(data)
            if data != json.loads(text):
                style = {"indent": 2} if "\n" in text else {"separators": (",", ":")}
                text = json.dumps(data, ensure_ascii=False, **style)
    sys.stdout.write(text)


def pull(state, rc):
    settings = load(SETTINGS)
    for key in settings:
        value = get(state, key)
        if value != MISSING:
            settings[key] = value
    save(SETTINGS, settings, 2)
    repo = load(MACROS)
    by_name = {m["name"]: m for m in repo}
    for macro in rc.get("macros", []):
        entry = {k: macro.get(k, "") for k in ("name", "content", "description")}
        if macro["name"] in by_name:
            by_name[macro["name"]].update(entry)
        else:
            repo.append({**entry, "id": macro["id"]})
    save(MACROS, repo, 1)
    print("pulled, review with: git diff gsender/")


def main():
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "state":
        filter_stdin(merge_state)
    elif command == "macros":
        filter_stdin(merge_macros)
    elif command == "pull":
        pull(load(LIVE)["state"], load(RC))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
