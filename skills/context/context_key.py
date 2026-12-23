"""Keys of `global` that the commands of the context system read from the i2c.yaml files: `global.capture.proposals`
(what a proposal does) and `global.plannotator` (the switch of the Inbox)."""
import os

import yaml


PROPOSALS_VALUES = ("confirm", "direct", "off")


def _checkout_root(folder):
    """The nearest folder at or above `folder` that holds a `.git` (a folder, or a file of a worktree)."""
    folder = os.path.abspath(folder)
    while True:
        if os.path.exists(os.path.join(folder, ".git")):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent


def _primary_checkout_of(repo):
    """The primary checkout of a repo folder: itself, or the owner of the git dir of a worktree."""
    dot_git = os.path.join(repo, ".git")
    if not os.path.isfile(dot_git):
        return repo
    try:
        with open(dot_git, encoding="utf-8") as handle:
            first = handle.readline().strip()
        if not first.startswith("gitdir:"):
            return repo
        gitdir = os.path.normpath(os.path.join(repo, first[len("gitdir:"):].strip()))
        with open(os.path.join(gitdir, "commondir"), encoding="utf-8") as handle:
            common = os.path.normpath(os.path.join(gitdir, handle.read().strip()))
    except OSError:
        return repo
    return os.path.dirname(common) if os.path.basename(common) == ".git" else repo


def _file_proposals(folder, block=None):
    """`global.capture.proposals` of the i2c.yaml in a folder, when the file holds the block (any blocks
    when none is named), else None. The YAML reads an unquoted `off` as false."""
    try:
        with open(os.path.join(folder, "i2c.yaml"), encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(data, dict) or (block is not None and block not in data):
        return None
    section = data.get("global")
    capture = section.get("capture") if isinstance(section, dict) else None
    value = capture.get("proposals") if isinstance(capture, dict) else None
    if value is False:
        return "off"
    return value if value in PROPOSALS_VALUES else None


def capture_proposals(folder):
    """What a proposal does, `confirm`, `direct` or `off`: the workspace file (the i2c.yaml above the
    primary checkout, with the block `workspace`) first, then the i2c.yaml of the checkout that holds
    `folder`, else `confirm`."""
    repo = _checkout_root(folder)
    if repo is None:
        return "confirm"
    primary = _primary_checkout_of(repo)
    for where, block in ((os.path.dirname(primary), "workspace"), (repo, None)):
        found = _file_proposals(where, block)
        if found:
            return found
    return "confirm"


SWITCH_OFF = ("off", "false", "no", "0")


def _file_switch(folder, block=None):
    """`global.plannotator` of the i2c.yaml in a folder, True or False, when the file holds the block (any
    blocks when none is named) and the key, else None. The YAML reads an unquoted `on` as true and `off` as
    false."""
    try:
        with open(os.path.join(folder, "i2c.yaml"), encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(data, dict) or (block is not None and block not in data):
        return None
    section = data.get("global")
    if not isinstance(section, dict) or section.get("plannotator") is None:
        return None
    value = section["plannotator"]
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() not in SWITCH_OFF


def plannotator_on(folder):
    """The switch `global.plannotator` for a folder: the workspace file (the i2c.yaml above the primary
    checkout, with the block `workspace`) first, then the i2c.yaml of the checkout that holds `folder`; True
    (on) when neither sets it."""
    repo = _checkout_root(folder)
    if repo is None:
        return True
    primary = _primary_checkout_of(repo)
    for where, block in ((os.path.dirname(primary), "workspace"), (repo, None)):
        found = _file_switch(where, block)
        if found is not None:
            return found
    return True
