# Taptrums

[Play Taptrums](https://taptrums.vercel.app)

Choose a song and chart edition, set your scroll speed, then play with **S D F · Space · J K L**. The public game opens at 282 px and 3× on a fresh browser. The catalog contains 328 chart entries, including Di Nagaaway, Tayo Lang, Clair de lune, and the classic O2Jam editions.

## Build the browser release

Run `python3 build.py` with Python 3.9 or later and about 5 GB of free space. It downloads the release archives, checks their SHA-256 digests, and extracts the game into `dist/`. Serve that directory with the two route rewrites in `vercel.json` for links to individual songs and the catalog API.

Chart Studio and the uploader run in the local authoring edition.

[Release files](https://github.com/abponcio/taptrums/releases/tag/v0.1.0)
