"""v0.4 Task 3: simple-fix spectral transforms (PREREGISTRATION.md item 8) and proxies-as-features.

Transforms are per spectrum (no fitted parameters), applied INSIDE the model's fit() and predict(), so a
test-time perturbation of the raw input passes through the transform before the model sees it.

  snv   standard normal variate per spectrum (Barnes et al. 1989, doi:10.1366/0003702894202201)
  cr    full-range continuum removal: R / upper convex hull over all retained bands
        (Clark & Roush 1984, doi:10.1029/JB089iB07p06329)
  sgd1  first derivative, Savitzky-Golay (window 11 bands, polyorder 2, per band index), applied per
        contiguous segment of retained bands, never across water gaps (Savitzky & Golay 1964,
        doi:10.1021/ac60214a047)
  clr   centred log-ratio: log R minus its mean over bands (Aitchison 1982, doi:10.1111/j.2517-6161.1982.tb01195.x)

PRISMA "retained bands" = the benchmark's audit list (PRISMA_DROP_AUDIT). Transformed values are written
back into the 230-band layout; dropped bands are set to 0, so they carry no information (constant
columns: ignored by PCA ranking, ExtraTrees and the band picker). S2 gets SNV and clr (item 8); for cr and
sgd1 the S2 input stays raw.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import savgol_filter

from .data import Bundle, prisma_keep
from .features import matrix
from .models_classical import HypeSpectralInFold, SkModel
from .proxies import proxy_matrix, upper_hull

TRANSFORMS = ("snv", "cr", "sgd1", "clr")
S2_TRANSFORMS = ("snv", "clr")
EPS = 1e-6  # floor for log / division; reflectance <= 0 does not occur in the cached means (checked in run)


def snv(X):
    mu, sd = X.mean(1, keepdims=True), X.std(1, keepdims=True)
    return (X - mu) / np.where(sd > 0, sd, 1.0)


def clr(X):
    L = np.log(np.maximum(X, EPS))
    return L - L.mean(1, keepdims=True)


def continuum_removed(X, wl):
    out = np.empty_like(X)
    for i in range(len(X)):
        h = upper_hull(wl, X[i])
        out[i] = X[i] / np.maximum(np.interp(wl, wl[h], X[i, h]), EPS)
    return out


def segments(idx):
    """Contiguous runs of band indices."""
    return np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)


def sg_derivative(X, keep_idx, window=11, poly=2):
    """X holds the retained bands only, in the order of keep_idx (full 230-band indices)."""
    out = np.empty_like(X)
    pos = 0
    for seg in segments(keep_idx):
        if len(seg) < window:
            raise ValueError(f"segment of {len(seg)} bands is shorter than the SG window {window}")
        out[:, pos:pos + len(seg)] = savgol_filter(X[:, pos:pos + len(seg)], window, poly, deriv=1, axis=1)
        pos += len(seg)
    return out


def transform_prisma(X, wl, kind):
    keep = prisma_keep(X.shape[1], "audit")
    Xk = X[:, keep]
    if kind == "snv":
        T = snv(Xk)
    elif kind == "cr":
        T = continuum_removed(Xk, wl[keep])
    elif kind == "sgd1":
        T = sg_derivative(Xk, np.where(keep)[0])
    elif kind == "clr":
        T = clr(Xk)
    else:
        raise KeyError(kind)
    out = np.zeros_like(X)
    out[:, keep] = T
    return out


def transform_s2(X, kind):
    return snv(X) if kind == "snv" else clr(X) if kind == "clr" else X


def transform_bundle(b: Bundle, kind: str) -> Bundle:
    """Every PRISMA spectrum (soil-pixel and patch means) and, for snv / clr, every S2 spectrum."""
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        store["prisma"] = transform_prisma(store["prisma"], b.wl["prisma"], kind)
        if "s2" in store:
            store["s2"] = transform_s2(store["s2"], kind)
    return nb


class Transformed:
    """Wraps any hv2bench model; the transform runs inside fit() and predict()."""

    def __init__(self, base, kind):
        self.base, self.kind = base, kind

    def fit(self, b, idx, Y, groups=None):
        self.base.fit(transform_bundle(b, self.kind), idx, Y, groups)
        self.info = getattr(self.base, "info", {})
        return self

    def predict(self, b, idx):
        return self.base.predict(transform_bundle(b, self.kind), idx)


# ----------------------------------------------------------------------------- proxies as features
def _proxies(b: Bundle, idx):
    """The nine pre-registered proxies from the whole-patch PRISMA mean and soil-masked S2 mean."""
    return proxy_matrix(b.patch["prisma"][idx], b.masked["s2"][idx], b.wl["prisma"], b.wl["s2"])


class _Impute:
    """Training-fold median for unavailable proxies (fitted in fit(); none expected with the audit list)."""

    def fit(self, P):
        self.med = np.nan_to_num(np.nanmedian(P, 0)) if np.isnan(P).any() else np.zeros(P.shape[1])
        self.n_missing = int(np.isnan(P).sum())
        return self

    def __call__(self, P):
        return np.where(np.isnan(P), self.med[None, :], P)


class SkModelProxies(SkModel):
    """Tuned ExtraTrees etc. on [PRISMA + S2 spectra, 9 proxies]."""

    def fit(self, b, idx, Y, groups):
        self.imp = _Impute().fit(_proxies(b, idx))
        return super().fit(b, idx, Y, groups)

    def _X(self, b, idx):
        return np.hstack([matrix(b, idx, self.inputs, self.drop), self.imp(_proxies(b, idx))])


class HypeSpectralInFoldProxies(HypeSpectralInFold):
    """In-fold winner with the 9 proxies appended to its design matrix before RFE."""

    def fit(self, b, idx, Y, groups=None):
        self._wl = (b.wl["prisma"], b.wl["s2"])
        hsi, msi = self._raw(b, idx)
        self.imp = _Impute().fit(proxy_matrix(hsi, msi, *self._wl))
        return super().fit(b, idx, Y, groups)

    def design(self, hsi, msi, wi):
        return np.hstack([super().design(hsi, msi, wi), self.imp(proxy_matrix(hsi, msi, *self._wl))])
