"""Path filter for core Python source files.

Same heuristic as the AIDev_BC_Analyser notebooks: keep .py files and drop
directories that typically do not contain core library source code.
"""

SOURCE_EXTENSIONS = [".py", ".pyx"]

# Matched against whole path components. A substring test (the old behaviour)
# also drops any path merely containing one of these as a fragment: 'metadata/'
# holds 'data/', 'latest/' holds 'test/', 'myrepo/' holds 'po/'. That silently
# hid real library code such as braket/jobs/metrics_data/.
EXCLUDED_DIRS = frozenset([
    ".env", ".ci", ".git", ".github", ".gitlab", ".hg", ".mypy_cache", ".out",
    ".pytest_cache", ".tox", ".venv", "__pycache__", "__test__",
    "__tests__", "assets", "benchmark", "benchmarks", "build", "data",
    "debian", "demo", "demos", "dist", "doc", "docs", "example", "examples",
    "extern", "fixtures", "i18n", "l10n", "locale", "man", "migrations",
    "node_modules", "po", "public", "sample", "samples", "scripts",
    "static", "target", "test", "testdata", "tests", "third_party",
    "thirdparty", "tools", "tutorial", "tutorials", "vendor", "www",
    # Test/dev trees that exact-component matching would otherwise let back in.
    # 'testing' is deliberately absent: cirq.testing / dimod.testing are shipped
    # public helper packages, unlike the non-distributed 'tests' tree.
    "dev_tools", "rtd_docs",
])


def _is_excluded_dir(part):
    """True for a directory holding tests, fixtures or dev tooling."""
    return (part in EXCLUDED_DIRS
            # project-specific fixture trees: json_test_data, modules_test_data
            or part.endswith("_test_data")
            # test packages: test_data, test_module_missing_testspec
            or part.startswith("test_"))


def _is_test_module(basename):
    """True for a module holding tests rather than library code.

    Excluding the tests/ directory but not this covers only one of the two
    layouts in use: Cirq and others put foo_test.py next to foo.py, and those
    modules ship in the wheel just like the rest of the package. They are not
    API all the same -- no documentation, no stability guarantee, and their
    removal is never announced as a breaking change.
    """
    stem = basename.rsplit(".", 1)[0]
    return stem.startswith("test_") or stem.endswith("_test")


# Modules that ship in the repository but are never importable as part of the
# installed distribution: they are run by packaging or test tooling instead.
# Nothing in them is public API under either reference definition -- AexPy
# inspects the installed package, where setup.py does not appear at all, and
# Zhang et al. extract APIs from the library's modules. qchem/setup.py put its
# install_requires list into the corpus as a "public module-level attribute".
BUILD_MODULES = frozenset(["setup", "conftest", "noxfile", "versioneer",
                           "setup_utils", "_setup"])


def _is_build_module(basename):
    """True for a packaging or test-configuration script."""
    return basename.rsplit(".", 1)[0] in BUILD_MODULES


def _is_private(name):
    """True for a leading-underscore name that is not a dunder (e.g. __init__)."""
    return name.startswith("_") and not (name.startswith("__") and name.endswith("__"))


def is_core_python_file(filename):
    if not isinstance(filename, str):
        return False
    if not any(filename.endswith(ext) for ext in SOURCE_EXTENSIONS):
        return False
    parts = filename.replace("\\", "/").split("/")
    for part in parts[:-1]:
        if _is_excluded_dir(part) or _is_private(part):
            return False
    if _is_test_module(parts[-1]) or _is_build_module(parts[-1]):
        return False
    # Skip private modules, compared on the stem so '_util.py' is caught
    return not _is_private(parts[-1].rsplit(".", 1)[0])
