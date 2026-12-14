#!/usr/bin/env python3
"""context-capture: the entry of the plugin hooks, called with the event name.

    context-capture prompt | propose | stop | compact | end

Stub of slice S1 of the change context-capture: the events are not built yet.
"""
import sys


def run_hook(argv):
    raise NotImplementedError("context-capture %s" % " ".join(argv))


if __name__ == "__main__":
    sys.exit(run_hook(sys.argv[1:]))
