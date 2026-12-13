# Install an existing rePatch build

Download the ux0 ZIP from [GitHub Releases](https://github.com/gabew100/Gnosia-Vita-English-Patch/releases) once the release is published. If no download appears, the candidate is still in testing. You need a legitimately owned, installed copy of the original game.

## Check compatibility

- Japanese PS Vita edition of Gnosia, title ID `PCSG01277`.
- Base game version. The v0.55-rc1 tester build wasn't verified with an official game update.
- An existing, working rePatch setup. This project does not install or configure rePatch itself.

Check the archive before copying anything:

```sh
python tools/verify_tester_zip.py Gnosia-English-v0.55-rc1-ux0.zip
```

A matching checksum identifies the known tester build. It does not establish compatibility on a different title ID, update, or emulator.

## Copy to the Vita

1. Close Gnosia. If `ux0:rePatch/PCSG01277` already exists, back it up outside the rePatch folder first. Keep your saves.
2. Extract the verified ZIP on your computer and copy its `rePatch` folder to the root of `ux0:`. Do not copy an outer extraction folder.
3. The overlay should be at `ux0:rePatch/PCSG01277/`, with `eboot.bin`, `self_auth.bin`, and `game_data/` under it. Leave `ux0:app/PCSG01277` unchanged.
4. Launch the game. Check English dialogue, the title screen, and Continue with a backed-up save.

To roll back, close the game and move the new `PCSG01277` overlay out of `ux0:rePatch/`. Restore the previous overlay from your backup if you had one. The base game and its saves should not be overwritten.

If something looks wrong, see the [testing checklist](testing.md). Reports should describe the problem without attaching the ZIP, executable, game files, or saves.
