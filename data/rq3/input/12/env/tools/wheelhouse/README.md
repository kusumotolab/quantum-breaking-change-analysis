Wheels built with `pip wheel --no-deps` (pip, py3.8 image) from the unmodified PyPI
sdists of releases uv 0.13 refuses to unpack: python-constraint 1.4.0 (`.tar.bz2`,
"non-PEP 625-compliant source distribution filename") and pandocfilters 1.4.2 / 1.4.3
(tar with hard-link members). pip installs these sdists as they are, so a developer
never saw a failure here; the wheels let uv do what pip did. Same name, same version.
Mounted read-only at /wheelhouse and passed to uv with --find-links.

PyYAML 5.4.1 for Python 3.10 (added 2026-10-18, for subject 14) is of another kind: PyPI has no
cp310 wheel of it, so it is built from its sdist, and the build tools are not in the lock. Under the
new side's --exclude-newer (2023-07-17T13:24:24-07:00) uv picks Cython 3.0.0 (on PyPI since
2023-07-17T15:18Z), which PyYAML 5.4.1 cannot be built with (AttributeError: cython_sources; fixed
in PyYAML 6.0.1). So the new side built only when a wheel built for the old side (cut off at
2023-06-30, Cython 0.29) was already in uv's cache, and failed on an empty cache. The wheel here is
built from the unmodified PyPI sdist (sha256 607774cb...a45e) with uv 0.13.0 in the py3.10 image,
`uv build --wheel --no-cache --exclude-newer 2023-06-30T22:26:14Z`, i.e. with the old side's build
tools (setuptools 68.0.0, wheel 0.40.0, Cython 0.29.35); no libyaml, so no C extension. Its 23
files are byte for byte those of the wheel uv had cached and every run used.
