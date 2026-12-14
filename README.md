# Groly for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mattiri&repository=groly&category=integration)

Bring the shopping lists of [Groly](https://github.com/peterthepeter/groly) — a
self-hosted app for grocery lists, checklists, recipes and meal planning — into
Home Assistant. The integration signs in to your Groly server with your Groly
account, shows every list your account can access as a native **To-do list**
entity and keeps both sides in sync: items you add, check off, rename or remove
in Home Assistant are written back to Groly, and changes made in Groly appear in
Home Assistant with the next update.

## Features

- **One To-do list entity per Groly list** — all lists of your account, including
  lists shared with you, show up in the Home Assistant *To-do lists* dashboard.
- **Two-way sync**: add, complete, reopen, rename and remove items from Home
  Assistant. Every change is sent to the Groly API and the list is refreshed
  right away.
- **Quantities as item description**: the quantity information of a Groly item
  is shown as the item description in Home Assistant (and written back as
  quantity information).
- **Automatic re-login** when the Groly session has expired.
- **Polling every 60 seconds**. Several Groly accounts can be added side by side
  (one config entry per Groly user).
- Full setup in the UI, including a dialog to change the URL or the credentials
  later.

## Requirements

- A running **Groly** instance ([peterthepeter/groly](https://github.com/peterthepeter/groly))
  that Home Assistant can reach, and a Groly user account. The integration uses
  the same API as the Groly web interface, so a regular Groly login is all you
  need.
- Home Assistant **2025.4** or newer (tested with 2026.12).

## Installation

### HACS (recommended)

1. Click the button above to add this repository to HACS, or add it manually:
   `Settings` → `Devices & services` → `HACS` → `⋮` → `Custom repositories`,
   repository `mattiri/groly`, category *Integration*.
2. Install **Groly** from HACS.
3. Restart Home Assistant.

### Manual installation

1. Copy the `custom_components/groly` folder into the `custom_components`
   directory of your Home Assistant configuration.
2. Restart Home Assistant.

## Configuration

1. Go to `Settings` → `Devices & services` → `Add integration` and search for
   **Groly**.
2. Enter:
   - **Groly URL** — the base URL of your Groly instance, for example
     `https://groly.example.com`
   - **Username** and **Password** — your Groly account.
3. Submit. Home Assistant signs in, verifies the session and creates one To-do
   list entity per list.

The URL and the credentials can be changed later via the integration's
*Configure* dialog.

## Entities

| Entity | Description |
| --- | --- |
| `todo` | One To-do list entity per Groly list, named after the list. Its state is the number of open items. Items can be added, renamed, completed/reopened and removed; Groly's quantity information is mapped to the item description. |

The usual To-do list services (`todo.add_item`, `todo.update_item`,
`todo.remove_item`, …) and triggers (`todo.item_added`, `todo.item_completed`, …)
work with these entities, so lists can also be filled by automations or via
Assist.

## Notes and limitations

- The integration polls Groly every 60 seconds; it does not receive push updates
  from Groly.
- Renaming an item is implemented as "remove and recreate" in Groly, so the item
  gets a new Groly ID. Its completed state is preserved.
- Authentication uses Groly's session cookie, just like the Groly web interface.
  The credentials are stored in the Home Assistant config entry.
- Whether an item is shown as completed in Home Assistant follows the *checked*
  flag of the item in Groly.

## Debugging

Add the following to your `configuration.yaml` and restart Home Assistant:

```yaml
logger:
  logs:
    custom_components.groly: debug
```

## Credits

- Integration by [Matti Riemer](https://github.com/mattiri).
- [Groly](https://github.com/peterthepeter/groly) itself — the self-hosted app for
  grocery lists and meal planning that this integration connects to — was
  developed by [peterthepeter](https://github.com/peterthepeter) and is released
  under the AGPL-3.0 license.

## Disclaimer

This is a community integration and is not affiliated with, endorsed by, or
supported by the Groly project.

## License

Copyright 2026 Matti Riemer

This project is licensed under the [Apache License 2.0](LICENSE) — the same
license Home Assistant itself uses.
