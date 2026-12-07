"""The client passes whatever arguments the model produced straight to the server."""


def dispatch(backend, tool, args):
    return getattr(backend, tool)(**args)
