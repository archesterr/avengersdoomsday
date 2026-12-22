# tools - rebuild the assets

Everything binary in this repo is generated, so you can rebuild or retune it (Ubuntu 24.04, `yaru-theme-*`, python3-numpy/pil/scipy, opencv, ffmpeg):

```bash
python3 tools/thor_colors.py                                   # self-check of the color mapping
python3 tools/build_thor_assets.py theme  ubuntu/Thor
python3 tools/build_thor_assets.py icons  icons-cursor/Thor-Icons
python3 tools/build_thor_assets.py cursor icons-cursor/Thor-Cursor
python3 tools/make_thor_art.py /tmp/art                        # wallpaper, avatar, login, new-tab art
python3 tools/build_thor_assets.py gdm    gdm/gnome-shell-theme.gresource gdm/thor-login.jpg
python3 tools/build_thor_sounds.py desktop/sounds/Thor/stereo
```

`make_thor_art.py` also needs `python3-cairocffi`. `thor_colors.yaru_remap` keeps every Yaru color's meaning; change the numbers at the top of that file to retune everything.
