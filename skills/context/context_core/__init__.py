"""The core library of the context log (compile-only stub of slice S1)."""


class Refused(Exception):
    """A record that fails its check."""


def append(run, type, body, *, by, phase=None, source=None, about=(), at=None):
    raise NotImplementedError("context_core.append")


def read(run):
    raise NotImplementedError("context_core.read")
