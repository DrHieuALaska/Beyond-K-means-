from importlib import import_module

from .base import Initializer, Seeding
from .capped_pp import CappedPlusPlusInitializer
from .greedy_pp import GreedyPlusPlusInitializer
from .kmeans_pp import KMeansPlusPlusInitializer
from .uniform import UniformInitializer

__all__ = ["Seeding", "seed_centers"]

BUILTIN_INITIALIZERS = {
    "uniform": UniformInitializer,
    "kmeans_pp": KMeansPlusPlusInitializer,
    "greedy_pp": GreedyPlusPlusInitializer,
    "capped_pp": CappedPlusPlusInitializer,
}


def _builtin_initializer(name, *, cap_factor=4.0, local_trials=None):
    options = {
        "greedy_pp": {"local_trials": local_trials},
        "capped_pp": {"cap_factor": cap_factor},
    }
    try:
        initializer_type = BUILTIN_INITIALIZERS[name]
    except KeyError:
        raise ValueError(f"Unknown seeding method {name!r}") from None
    return initializer_type(**options.get(name, {}))


def _custom_initializer(name, spec):
    path = spec["class"]
    module_name, separator, class_name = path.partition(":")
    if not separator or not class_name.isidentifier() or not all(part.isidentifier() for part in module_name.split(".")):
        raise ValueError(f"Initializer {name!r} needs a class path in the form 'package.module:ClassName'")
    try:
        initializer_type = getattr(import_module(module_name), class_name)
    except (ImportError, AttributeError) as error:
        raise ValueError(f"Cannot load initializer {name!r} from {path!r}: {error}") from error
    if not isinstance(initializer_type, type) or not issubclass(initializer_type, Initializer):
        raise ValueError(f"Initializer {name!r} must reference an Initializer subclass")
    try:
        return initializer_type(**spec.get("options", {}))
    except (TypeError, ValueError) as error:
        raise ValueError(f"Cannot configure initializer {name!r}: {error}") from error


def build_initializers(config):
    custom = config.get("initializers", {})
    return {
        name: _custom_initializer(name, custom[name]) if name in custom else _builtin_initializer(
            name, cap_factor=config.get("cap_factor", 4.0), local_trials=config.get("greedy_local_trials")
        )
        for name in config["methods"] if name != "oracle"
    }


def seed_centers(points, k, rng, method, *, cap_factor=4.0, local_trials=None):
    """Compatibility entry point for callers using a built-in method name."""
    initializer = _builtin_initializer(method, cap_factor=cap_factor, local_trials=local_trials or None)
    return initializer.seed(points, k, rng)
