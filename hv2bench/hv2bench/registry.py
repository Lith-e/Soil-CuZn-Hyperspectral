"""Model name -> constructor."""
from __future__ import annotations

from .models_classical import SPECS, HypeSpectral, HypeSpectralInFold, SkModel

DEEP = ["cnn1d", "rnn", "sformer", "s2mamba", "gmamba", "edl"]
HS_MODELS = {"hypespectral": HypeSpectral, "hypespectral_infold": HypeSpectralInFold}  # prisma+s2 only


def available():
    return list(HS_MODELS) + list(SPECS) + DEEP


def build(name: str, inputs: str, seed: int, tune: int = 0, n_jobs: int = -1, **kw):
    if name in HS_MODELS:
        if inputs != "prisma+s2":
            raise ValueError(f"{name} is defined on prisma+s2 only")
        extra = {k: kw[k] for k in ("drop_bands", "filter_all") if k in kw and name == "hypespectral_infold"}  # v0.6
        return HS_MODELS[name](n_estimators=kw.get("hs_trees", 5000), rfe_trees=kw.get("hs_rfe_trees", 1000),
                               n_jobs=n_jobs, **extra)
    if name in SPECS:
        return SkModel(name, inputs=inputs, tune=tune, n_jobs=n_jobs, seed=seed)
    if name in DEEP:
        from .models_deep import TorchModel  # imported lazily: torch is optional for classical runs
        # v0.3: deep models honour --tune (inner grouped random search, seeded per fold via tune_seed)
        return TorchModel(name, inputs=inputs, seed=seed, tune=tune, **{k: v for k, v in kw.items() if k in
                          ("epochs", "patience", "lr", "wd", "batch", "device", "verbose", "scan", "tune_seed",
                           "width", "dropout")})
    raise KeyError(f"unknown model {name}; choose from {available()}")
