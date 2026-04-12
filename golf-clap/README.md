# golf-clap

A Claude Code plugin that plays a random short sound clip on the **first prompt
of each session** — a polite golf clap to kick things off.

- Cross-platform: macOS, Linux, Windows (git-bash / msys / cygwin)
- Fires once per session, not on every prompt
- Random pick with no-repeat vs. the previous session
- Silent if you haven't added any clips yet (safe to install before supplying audio)
- Opt-out with `CLAUDE_SOUNDS=0`

## Add your sounds

Drop up to 5 short clips (~1s each) into `sounds/`. Supported: `.wav`, `.mp3`,
`.ogg`, `.aiff`. `.wav` is the safest bet — every built-in OS player handles it.

Recommended: 16-bit PCM, 44.1 kHz, mono, normalized with `ffmpeg -af loudnorm`
so no single clip is jarringly louder than the rest.

## Install

### Option A: directly from GitHub (recommended once the repo exists)

Add the marketplace in `~/.claude/settings.json` (or project `.claude/settings.json`):

```json
{
  "extraKnownMarketplaces": {
    "golf-clap": {
      "source": "github",
      "repo": "<your-user>/golf-clap"
    }
  },
  "enabledPlugins": {
    "golf-clap@golf-clap": true
  }
}
```

Then run `/plugin` inside Claude Code to fetch it, or just restart.

### Option B: local directory (for development)

```json
{
  "extraKnownMarketplaces": {
    "golf-clap": {
      "source": "directory",
      "path": "/absolute/path/to/golf-clap"
    }
  },
  "enabledPlugins": {
    "golf-clap@golf-clap": true
  }
}
```

## Configuration

| Env var | Default | Effect |
|---|---|---|
| `CLAUDE_SOUNDS` | `1` | Set to `0` to mute without uninstalling |

## How it works

`hooks/hooks.json` registers a `UserPromptSubmit` hook that runs
`scripts/play-random.sh` in the background. The script reads the hook's stdin
JSON, extracts `session_id`, and uses an atomic `mkdir` in `$TMPDIR` as a
per-session marker — any second invocation in the same session finds the marker
already present and exits silently.

State files (safe to delete any time):

- `$TMPDIR/claude-golf-clap-last` — path of the last clip played
- `$TMPDIR/claude-golf-clap-session-<id>/` — marker for each session that has fired

## Publishing this as a standalone repo

Right now this lives inside the parent repo. To publish it as its own
`golf-clap` repo:

```bash
# From the parent repo root:
git subtree split --prefix=golf-clap -b golf-clap-split

# Create a new repo on GitHub named "golf-clap", then:
cd /tmp && git clone --branch golf-clap-split /path/to/parent-repo golf-clap
cd golf-clap
git remote set-url origin git@github.com:<your-user>/golf-clap.git
git push -u origin golf-clap-split:main
```

## License

MIT
