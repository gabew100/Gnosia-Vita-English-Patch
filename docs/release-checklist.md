# Before publishing

## Documentation and tools

The repo can serve as the public documentation for the project without shipping a patch download. Before changing visibility, confirm contributor credits and choose a license for project-owned code. Review the outgoing tree, history, and Releases tab. Do not import private history, game files, tester links, saves, device captures, or credentials.

## Playable download

The tester build already uses rePatch. rePatch is how the Vita loads the overlay; it doesn't remove the actual game files from the ZIP.

- [ ] Confirm redistribution permission for anything packaged, or finish a local builder that takes game inputs from the player and generates the rePatch overlay on their computer.
- [ ] Verify exact input versions and reproducible output. Existing research tools alone don't rebuild v0.55-rc1. The private build used a Vita executable and official localized text and art; a binary delta is not automatically free of that material.
- [ ] Freeze a candidate and complete the [physical Vita tests](testing.md).
- [ ] Review the final asset and checksum without uploading saves, game inputs, or device files.
- [ ] Get owner approval before making the repository or release public.

The old tester ZIP and its GitHub draft are deliberately separate. There is no public download in this repo.
