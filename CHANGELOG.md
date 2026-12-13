# Changelog

## v1

This is the same build previously tested as v0.55-rc1. Compared with v0.53:

- Dialogue allows up to 62 characters per line. Names and roles inserted at runtime are wrapped after substitution, and existing English line breaks are kept when they fit.
- Ellipses are rendered consistently as three periods.
- Engineer and Doctor reports retain their final row.
- Info popups fit their text more closely, including investigation results and skill unlocks.
- The images and resource override are unchanged from v0.53.

A popup with several long names can still split a word at the 40-column edge. This was also possible in earlier builds. This is a release candidate; a full fresh pass on physical hardware has not been recorded here.
