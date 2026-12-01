# Rendering regressions

Use Python 3.11+, install Typst and `python -m pip install -r tests/requirements.txt`, then run:

```sh
python tests/check.py --typst typst --output /tmp/cv-regression
```

The runner tests the checked-out `lib.typ`, not the published preview package.
It checks that the template import matches the version in `typst.toml` before
replacing that import with the local library for testing.
It compiles a focused fixture and the complete template using Typst's bundled
Libertinus Serif font. It checks compiler warnings, bullet alignment across
three nesting levels, wrapped text and entry headers, numbered-list content,
and clickable default/custom link icons. Generated PDFs remain in the output
directory for visual review.

The baseline tolerance is 0.25pt: older Typst versions have small font-weight
metric differences for bold entry headings. The original 0.15.1 bug produces
0.6pt (filled) and 2.1pt (hollow) offsets, which fail this check.

CI runs the checks on 0.14.2, 0.15.1 (the reported version), and the latest stable
Typst release on each push/PR. `latest` intentionally tracks future releases;
this detects regressions without promising identical rendering in every future
compiler version. Use `workflow_dispatch` to check a new release without a code
change.

To verify that the checks catch the original bugs, export an earlier `lib.typ`
and pass it with `--library /path/to/baseline-lib.typ`. The old library should
fail for both raw-text warnings and bullet offsets on Typst 0.15.1.
