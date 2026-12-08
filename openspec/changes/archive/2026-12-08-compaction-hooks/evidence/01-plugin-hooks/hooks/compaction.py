"""PROTOTYPE, throwaway: the hook script of the runnable check. Not product code."""
import json
import os
import sys

mode = sys.argv[1]
data = json.load(sys.stdin)
out = os.environ.get("CHECK_OUT", "")
if mode == "pre":
    if out:
        with open(os.path.join(out, "plugin-root.txt"), "w") as f:
            f.write(os.environ.get("CLAUDE_PLUGIN_ROOT", "UNSET") + "\n")
    print('Start the summary with the line "CHECK-PRE-OK".')
elif mode == "start":
    print("CHECK-START-OK: this line comes from the hook of the plugin, after a compaction.")
elif mode == "post" and out:
    with open(os.path.join(out, "summary.md"), "w") as f:
        f.write(data.get("compact_summary", ""))
