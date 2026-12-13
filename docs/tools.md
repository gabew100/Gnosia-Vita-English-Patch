# Local development tools

The Python scripts are for local research and development, using game inputs you supply. Run them in an isolated Python environment with UnityPy installed for the Unity readers. Keep input files and generated files outside this repository.

| Tool | What it does |
| --- | --- |
| `inventory_unity_sprites.py` | Lists Unity sprites, atlas rectangles, and packing flags. |
| `extract_unity_graphics.py` | Extracts textures and optional sprites to a local directory. |
| `extract_unity_textassets.py` | Inventories Unity TextAsset records and optionally extracts them locally. |
| `extract_gnosia_steam_text.py` | Reads text tables from a local Steam Unity asset file. |
| `normalize_dialogue_ellipses.py` | Normalizes punctuation and identifies standalone pause strings. |

Example commands, with local paths substituted:

```sh
python tools/inventory_unity_sprites.py /path/to/local.bundle --output /path/to/scratch/sprites.tsv
python tools/extract_gnosia_steam_text.py /path/to/local/sharedassets.assets --output /path/to/scratch/text
python -m unittest discover -s tests -v
```

The tests use synthetic strings. They don't check real game files or the behavior of the Vita executable. This subset isn't a complete Vita patch build pipeline.
