"""Start a named worker session of the chief of staff, or print the start line.

Call: python3 start_worker.py [--print] --name <run name>
        --model <model> --effort <effort> --brief <path of the brief>
        --folder <folder to start in> [--starter <name of the session that starts the worker>]

The start line is one line of shell words. The name comes first and again as the
name of Remote Control. The prompt is the last word, so the flag of Remote Control
never takes it. The prompt gives the worker the name of its session word for word, because a
session cannot see its own name flag, and it holds the path of the brief. With --starter the prompt
also names the starter word for word and tells the worker to send its session message to that
session. The starter stands only in the prompt, and its form is not checked: it may hold spaces.
Without --starter the prompt names no starter. `claude` has no flag
for the working folder, so the script starts it with that folder as its working folder. The
printed line leaves the folder out: it is the line to run inside --folder.

Exit 0: the line was printed (with --print) or the session was started.
Exit 2: the name is not a run name (`context-print name` without `--new` refuses it; the script
prints its line), or (without --print) the folder is not a folder
or the `claude` program is missing. No session starts.
Exit 3: `claude` ended with status 0 but its output holds no `claude attach <id>` line, so
there is no id. The message names `claude agents`, which lists the sessions.
Exit 4: the session started and the script printed its id, but the session file was not written.
Exit 1: `claude` ended with a status other than 0 that is also 2, 3 or 4. The message holds that
status. Any other status of `claude` is the exit status of the script.

After a start the script prints the id and `claude attach <id>`, and writes the session file
`<brief name without suffix>.session.json` beside the brief. It holds the id, the name and the
folder. The file holds one worker and is no register of workers.
"""

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

CONTEXT_PRINT = Path(__file__).resolve().parent.parent / "context" / "context-print.py"
NO_ID = 3
NO_FILE = 4
TAKEN = (2, NO_ID, NO_FILE)
ATTACH = re.compile(r"\bclaude attach (\S+)")


def find_id(output):
    """The id on the first `claude attach <id>` line of the output, or None."""
    match = ATTACH.search(output)
    return match.group(1) if match else None


def write_session_file(brief, session_id, name, folder):
    """Write the session file beside the brief and return its path."""
    stem = os.path.splitext(os.path.basename(brief))[0]
    path = os.path.join(os.path.dirname(os.path.abspath(brief)), stem + ".session.json")
    with open(path, "w") as handle:
        json.dump({"id": session_id, "name": name, "folder": os.path.abspath(folder)},
                  handle, indent=2)
        handle.write("\n")
    return path


def name_refusal(name):
    """None when `context-print name` (without `--new`) accepts the name as a run name, else its refusal line."""
    res = subprocess.run([sys.executable, str(CONTEXT_PRINT), "name", "--title", name],
                         capture_output=True, text=True)
    if res.returncode == 0:
        return None
    return (res.stderr or res.stdout).strip() or "the name check refused %r" % name


def start_words(name, model, effort, brief, starter=None):
    # A session cannot see its own name flag, so the prompt gives the name word for word.
    prompt = ("Load the skill idea-to-code:worker first. "
              "Your session is named %s, exactly like that. "
              "Then open your thread under that name. "
              "Then read the brief at %s." % (name, brief))
    if starter is not None:
        # A worker cannot tell which session started it, so the prompt names the starter.
        prompt += (" Your starter is the session named %s, exactly like that. "
                   "Send your session message to that session." % starter)
    return [
        "claude", "--bg",
        "--name", name,
        "--remote-control", name,
        "--model", model,
        "--effort", effort,
        prompt,
    ]


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print", dest="print_only", action="store_true",
                        help="print the start line and start no session")
    parser.add_argument("--name", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--folder", required=True)
    parser.add_argument("--starter",
                        help="name of the session that starts the worker; the prompt names it")
    args = parser.parse_args(argv)

    refusal = name_refusal(args.name)
    if refusal is not None:
        print(refusal, file=sys.stderr)
        return 2

    words = start_words(args.name, args.model, args.effort, args.brief, args.starter)
    if args.print_only:
        print(shlex.join(words))
        return 0

    # The output goes to a file, not to a pipe: a background service that `claude` starts
    # may keep a pipe open, and the script would wait for it.
    with tempfile.TemporaryFile("w+") as out:
        try:
            status = subprocess.run(words, cwd=args.folder, stdout=out,
                                    stderr=subprocess.STDOUT).returncode
        except (FileNotFoundError, NotADirectoryError) as err:
            print("Cannot start the session: %s" % err, file=sys.stderr)
            return 2
        out.seek(0)
        output = out.read()

    if status != 0:
        sys.stderr.write(output)
        if status in TAKEN:
            print("`claude` ended with status %d. The script returns 1, because %d has another "
                  "meaning here." % (status, status), file=sys.stderr)
            return 1
        return status

    session_id = find_id(output)
    if session_id is None:
        sys.stderr.write(output)
        print("The output of `claude` holds no `claude attach <id>` line, so the id of the "
              "session is unknown. Run `claude agents` to list the sessions and find it.",
              file=sys.stderr)
        return NO_ID

    print("id %s" % session_id)
    print("claude attach %s" % session_id)
    try:
        write_session_file(args.brief, session_id, args.name, args.folder)
    except OSError as err:
        print("The session %s started, but its session file was not written: %s"
              % (session_id, err), file=sys.stderr)
        return NO_FILE
    return 0


if __name__ == "__main__":
    sys.exit(run())
