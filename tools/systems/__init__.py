"""The cards, by model id. Each module registers its builders with @card; a builder returns a craft.Model."""
import importlib
import pkgutil

REGISTRY = {}   # model id -> builder
SHARED = {}     # system id -> model id, for systems that use another system's card


def card(*ids):
    """Registers a builder for one or more model ids; it's called with the id."""
    def register(fn):
        for i in ids:
            if i in REGISTRY:
                raise ValueError(f'{i} is registered twice')
            REGISTRY[i] = fn
        return fn
    return register


def share(system, model):
    SHARED[system] = model


ERRORS = {}     # module -> the error that stopped it loading


def load_all():
    """Imports every card module. One that fails to load is reported in ERRORS and skipped, so a card being written
    in one module doesn't stop the cards of the others being built."""
    for info in pkgutil.iter_modules(__path__):
        try:
            importlib.import_module(f'{__name__}.{info.name}')
        except Exception as e:  # noqa: BLE001 - reported to whoever builds, with the module's name
            ERRORS[info.name] = f'{type(e).__name__}: {e}'
    return REGISTRY


share('msx', 'msx1')
