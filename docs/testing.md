# Compatibility and testing

The tester build is for the Japanese PS Vita edition (`PCSG01277`), base version without an official game update. It was packaged for an existing rePatch setup on physical hardware. Other title IDs, updated builds, and emulators are unverified here. There is no download in this repo.

If testing with an authorized build, keep a backup of saves and any existing overlay. Test against the base version first; record the version, device, and candidate. Revert by disabling or moving the overlay rather than modifying the base game.

| Test | What to verify |
| --- | --- |
| Start and load | Cold start to title, New Game, return to menu, and reload a save. |
| Discussion dialogue | A long line containing substituted names wraps without clipping or leaving a lone word on a row. |
| Morning announcement and investigation | The last line is visible; no unexpected empty row. |
| Engineer and Doctor reports | The result and final line remain visible. |
| Role reveals, skill unlocks, and tutorials | Short popups fit; long rule text is not cut off. |
| Data, Help, and Options | Labels, selector highlights, and navigation prompts remain legible. |
| Suspend and resume | The game returns to the same point and can still load a save. |
| Ending and credits | Finish at least one route without broken text or a freeze. Mark spoilers when reporting. |

When reporting a bug, include the build version, scene or menu, what you expected, and what happened. Don't attach game files or saves to public issues.
