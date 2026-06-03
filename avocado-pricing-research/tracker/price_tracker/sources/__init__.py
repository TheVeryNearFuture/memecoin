"""Source adapters. Each module exposes a `Source` class implementing BaseSource."""

from .base import BaseSource, FetchError
from . import abares, avocados_aus, comtrade, selina_wamucii, singstat

REGISTRY = {
    "singstat": singstat.Source,
    "comtrade": comtrade.Source,
    "abares": abares.Source,
    "avocados_aus": avocados_aus.Source,
    "selina_wamucii": selina_wamucii.Source,
}


def get(name: str) -> BaseSource:
    if name not in REGISTRY:
        raise KeyError(f"unknown source: {name}. known: {sorted(REGISTRY)}")
    return REGISTRY[name]()


def all_sources():
    return [cls() for cls in REGISTRY.values()]


__all__ = ["BaseSource", "FetchError", "REGISTRY", "get", "all_sources"]
