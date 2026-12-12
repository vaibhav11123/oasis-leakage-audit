"""The one place the data root is set.

Every script in this repository reads and writes under one root, taken from the
environment variable OASIS_AUDIT_DATA_ROOT. Nothing else in the tree hardcodes a
path. Set it once, in the environment or in the Makefile, and every experiment
finds its inputs and writes its outputs under it.

The default is ~/oasis-audit-data. The layout under it, one directory per
experiment that needs its own working files, is documented in
docs/data-availability.md:

    <root>/kaggle/Data        the Kaggle OASIS-1 2D slice JPEG tree
    <root>/predictions        subject-level and slice-level prediction exports
    <root>/oasis_release      OASIS-1 discs, clinical workbook, reliability workbook
    <root>/wrong_label        the 205-panel wrong-label run's features and outputs
    <root>/crossover          the crossover run's 24^3 volumes and outputs
    <root>/dallas             ds004856 volumes, blocks, features, outputs
    <root>/onharmony          ds004712 images, features, outputs
    <root>/official_mlp       the 205-panel feature array and cohort, built by 11
    <root>/table2             the Table 2 re-run's sessions, volumes, features, outputs
    <root>/identity           the identity protocol's panel run, reliability features, outputs
    <root>/smoothing          the Route A smoothing test's slice cache, scratch and outputs
"""
import os

VAR = "OASIS_AUDIT_DATA_ROOT"
DEFAULT = os.path.expanduser("~/oasis-audit-data")


def root(*parts):
    """Absolute path under the one data root, created on demand."""
    base = os.environ.get(VAR) or DEFAULT
    p = os.path.join(base, *parts)
    return p


def ensure(*parts):
    """As root(), but makes the directory."""
    p = root(*parts)
    os.makedirs(p, exist_ok=True)
    return p
