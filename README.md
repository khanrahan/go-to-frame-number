# Go To Frame Number
Plugin for [Autodesk Flame](http://www.autodesk.com/products/flame)

Move the positioner to specified frame for selected clips and/or sequences.

![screenshot](screenshot.png)

## Compatibility
|Script Version|Flame Version|
|---|---|
|v3.X.X|Flame 2025 and newer|
|v2.X.X|Flame 2022 up to 2024.2|
|v1.X.X|Flame 2021 up to 2021.2|

## Installation
Download the latest release from [Github](https://github.com/khanrahan/go-to-frame-number/releases).

Extract the zip and copy the `go-to-frame-number-#.#.#/` folder to the appropriate location below:

### Flame 2025 and newer
To make available to all users on the workstation, copy the folder to `/opt/Autodesk/shared/python/`

For specific users, copy the folder to the appropriate path below...
|Platform|Path|
|---|---|
|Linux|`/home/<user_name>/flame/python/`|
|Mac|`/Users/<user_name>/Library/Preferences/Autodesk/flame/python/`|

**Upgrading from an earlier release?** Delete the old single `go_to_frame_number.py` from your python folder first.  Otherwise Flame loads both copies and the menu item shows up twice.

### Flame 2021 up to 2024.2
These versions use the older v1.X.X and v2.X.X releases, which are a single script.

To make available to all users on the workstation, copy `go_to_frame_number.py` to `/opt/Autodesk/shared/python/`

For specific users, copy `go_to_frame_number.py` to `/opt/Autodesk/user/<user name>/python/`

### Last Step
Finally, inside of Flame, go to Flame (fish) menu `->` Python `->` Rescan Python Hooks

## Menus
 - Right-click selected clips and/or sequences on the Desktop `->` Navigate... `->` Go to Frame Number
 - Right-click selected clips and/or sequences in the Media Panel `->` Navigate... `->` Go to Frame Number

## Acknowledgments
UI Templates courtesy of [pyflame.com](http://www.pyflame.com)
