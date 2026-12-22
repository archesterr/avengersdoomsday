# tools - rebuild the assets

Everything binary in this repo is generated, so you can rebuild or retune it (Ubuntu 24.04, `yaru-theme-*`, python3-numpy/pil/scipy, opencv, ffmpeg):

```bash
python3 tools/rogers_colors.py                                   # self-check of the color mapping
python3 tools/build_rogers_assets.py theme  ubuntu/Rogers
python3 tools/build_rogers_assets.py icons  icons-cursor/Rogers-Icons
python3 tools/build_rogers_assets.py cursor icons-cursor/Rogers-Cursor
python3 tools/make_rogers_art.py /tmp/art                        # wallpaper, avatar, login, new-tab art
python3 tools/build_rogers_assets.py gdm    gdm/gnome-shell-theme.gresource gdm/rogers-login.jpg
python3 tools/build_rogers_sounds.py desktop/sounds/Rogers/stereo
```

`make_rogers_art.py` also needs `python3-cairocffi`. `rogers_colors.yaru_remap` keeps every Yaru color's meaning; change the numbers at the top of that file to retune everything.
