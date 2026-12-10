## What & why

<!-- One small change. If this branch is older than a day, split it. -->

## Checklist

- [ ] Title is a Conventional Commit (`feat:`, `fix:`, `deprecate:`, `feat!:` …). It becomes the squash commit and decides the next version
- [ ] Unfinished public API lives in `tbd_demo.experimental` (no semver promise)
- [ ] Removing or changing public API? Deprecate first (`@deprecated`, a release with the warning), remove in the next major
- [ ] Tests added; new warnings are asserted (`pytest.deprecated_call`), since the suite treats warnings as errors
