# Hermes MiniMax Quota

A Hermes Desktop status-bar plugin showing MiniMax Coding Plan quota for the current 5-hour and weekly windows.

## Requirements

- Hermes Agent/Desktop with the Desktop Plugin SDK
- MiniMax OAuth configured in Hermes:

  ```bash
  hermes auth add minimax-oauth
  ```

## Install

```bash
git clone https://github.com/dtg01100/hermes-minimax-quota.git
cd hermes-minimax-quota
./install.sh
```

Then fully restart Hermes Desktop. If necessary, run **Reload desktop plugins** from the command palette.

The installer copies:

- the native desktop contribution to `~/.hermes/desktop-plugins/minimax-quota/`
- the Python backend to `~/.hermes/plugins/minimax-quota/`
- enables the backend with `hermes plugins enable minimax-quota`

For a named Hermes profile, set `HERMES_HOME` before installing.

## Uninstall

```bash
./uninstall.sh
```

Then restart Hermes Desktop.

## Display

The status bar shows the current-window percentage, for example:

```text
MiniMax 89%
```

Hovering shows both quota windows and reset timing. Some MiniMax plans expose authoritative percentages but zero/missing request totals; in that case the tooltip intentionally displays percentage-only values rather than misleading `0 left` counts.

## Security

The renderer never receives the MiniMax OAuth token. The Python backend reads it from Hermes's credential store and performs a read-only request to MiniMax's Coding Plan remains endpoint.

## License

MIT
