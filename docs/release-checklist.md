# Release checklist

The downloadable patch belongs in [GitHub Releases](https://github.com/gabew100/Gnosia-Vita-English-Patch/releases). Keep the ZIP out of Git history. The old private development archive stays separate.

- [x] Publish the tester ZIP as the v1 prerelease in the private repository, with its checksum and title ID.
- [x] Document the base-game requirement, rePatch install steps, and rollback.
- [ ] Check credits and choose a license for project-owned code. That license does not cover game assets.
- [ ] Confirm that the files packaged in the public release can be redistributed. Requiring a legitimately owned game is a compatibility requirement, separate from permission to share the contents of the overlay.
- [ ] Complete remaining [physical Vita tests](testing.md) before calling the build stable.
- [ ] Review the exact assets, repo visibility, and Git history before publishing. Keep private tester links, original game inputs, saves, and device data out.
- [ ] Publish and change visibility only after the owner explicitly approves those steps.
