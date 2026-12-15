<p align="center">
  <img src="resources/icons/app.png" width="96" alt="MapGenie Mini logo">
</p>

<h1 align="center">MapGenie Mini</h1>

<p align="center">
  A small, dark, single-purpose Windows viewer for <a href="https://mapgenie.io">MapGenie</a> interactive game maps.<br>
  Built to live on your second monitor while you play.
</p>

> **Unofficial project.** MapGenie Mini is not affiliated with or endorsed by MapGenie. It loads the real
> MapGenie website; it does not copy, recreate or redistribute any map data.

## Why

Keeping a full browser open next to a game just for a map is heavy. MapGenie Mini is one window with one
browser view, a persistent profile and almost no interface, so the map gets the screen.

## Features

- Loads the real MapGenie site (default: Phantom Blade Zero), including markers, filters, search, login and progress tracking
- Cookies, local storage and cache persist between sessions
- Accepts any `https://mapgenie.io/...` address; other sites are refused in the address bar
- Choose which display it opens on, and it remembers position and size
- If a monitor loses power or is unplugged, the window moves to the main display and returns when the monitor does
- Always-on-top, borderless mode and fullscreen
- Optional ad blocking by domain list (`resources/blocklist.txt`), toggled from the toolbar
- Zoom controls, back, forward, refresh, home and a clear-cache button
- Offline banner when the connection drops, and a reload prompt when it returns
- Event-driven only: no background polling, one browser instance

## Keyboard shortcuts

| Key | Action |
|---|---|
| F5 | Refresh |
| F11 | Toggle fullscreen |
| Esc | Exit fullscreen |
| Ctrl + Plus / Minus | Zoom in / out |
| Ctrl + 0 | Reset zoom |
| F8 | Toggle always-on-top |
| F9 | Bring the window to the main monitor |

## Install

### Option 1: build the `.exe` (Windows 10/11, 64-bit)

1. Install [Python 3.10+](https://www.python.org/downloads/) and tick **Add to PATH**.
2. Double-click `build.bat`.
3. Run `dist\MapGenieMini\MapGenieMini.exe`. Keep the whole `MapGenieMini` folder together.

### Option 2: build with GitHub Actions

Push the repository to GitHub, open **Actions → build-exe → Run workflow**, then download the
`MapGenieMini-windows` artifact.

### Option 3: run from source

```
pip install -r requirements.txt
python main.py
```

No separate browser or runtime install is needed; the Chromium engine is bundled through Qt WebEngine.

## Project layout

```
main.py            entry point and error dialog
app/viewer.py      window, toolbar, shortcuts, monitor handling
app/browser.py     persistent web profile and popup handling
app/logic.py       URL validation and window clamping (unit tested)
resources/icons/   app icon
tests/             pytest tests
build.bat          local Windows build
```

## Your data

Settings are stored in your user profile (`%APPDATA%`), and the browser profile (cookies, storage, cache) in
`%LOCALAPPDATA%`, under `MapGenieMini`. Delete those folders to reset everything. **Clear cache** keeps
your login and saved progress.

## Offline use

The disk cache and site storage persist, so previously loaded content may appear without a connection.
**Offline map viewing has not been verified and may not work.** Saving a map area for offline use is not
implemented; check MapGenie's terms before attempting it.

## Performance

Performance is the motivation for this project, but no benchmark results have been published yet.
`benchmark.py` measures private RAM and CPU for a process, so you can compare MapGenie Mini against your
browser on the same map. Read GPU usage in Task Manager → Details.

```
pip install psutil
python benchmark.py MapGenieMini.exe
```

## Known limitations

- Windows only (the code is Qt, but only Windows has been targeted)
- Social logins (e.g. Google) sometimes reject embedded browsers
- Not yet tested across all monitor setups

## Contributing

Issues and pull requests are welcome. Please keep the app small and focused on MapGenie: no bookmarks,
extensions or general browser features.

## License

Add a license of your choice (MIT is a common default) before publishing.
