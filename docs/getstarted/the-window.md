# The window

The view fills the window. The controls lie on it.

## On the view

| Place | What it holds |
|---|---|
| Top left | The W mark (About), the file name, the menus as icons. |
| Top centre | View icons in groups: projection; the six sides; one pane, four panes, maximize; zoom extents. Hover for the name. **···** opens the view menu. |
| Under the views | The history strip. Click a step to go to it. |
| Left edge | The tool rail: the count of the selection, then the tools for it, as icons. **⋯** shows more. **+** opens the Library of all tools. |
| Right edge | Display icons: Shaded, Wire, Ghosted; Zebra, Curvature, Draft; Technical, Rendered, Raytraced; Anaglyph. |
| Bottom left | The selection: the count, the kind, the measure. |
| Bottom centre | The prompt of the running tool, its options and short news, then the command line. |
| Bottom right | Grid, Snap, Ortho. **···** opens each object snap. |

## The column

1. **Model / Review.** Model shows the tools. Review shows the cards: measure, analysis, Copilot, layers.
2. **Tools.** Click a family name to open it. Click a tool to start it.
3. **Properties, Layers.** Each is one line until you click it. One opens at a time. Layers has a Sheets tab.
4. **The card.** The running tool and its prompt. **Done** ends the tool. **Cancel** stops it.

The Copilot icon and the console icon are at the top of the column. The console is a drawer under the view: history, script and Copilot.

## Four panes

**Four panes** shows four views. Each pane has its title and menu. The controls move to bands above and below the panes.

## Menus

**View › Model**, **View › Review**: change the mode.
**View › Properties**, **Layers**, **Sheets**: open that panel.
**View › Console**: open or close the drawer.

## The old layout

Set the environment variable `SERP3D_SHELL=classic` to use the toolbars and docks of earlier versions.

## Navigation

**Settings › Navigation** sets how the mouse and keys move the view.

| Preset | Orbit | Pan | Zoom | Right click |
|---|---|---|---|---|
| Witness (default) | Right drag | Shift + right drag | Wheel, Ctrl + right drag | Enter: repeat the last command |
| Blender | Middle drag | Shift + middle drag | Wheel, Ctrl + middle drag | Open the menu |

The Blender preset also gives:

- **Number pad:** 1 front, 3 right, 7 top (Ctrl: the opposite side), 5 parallel or perspective, 9 the opposite view, 2 4 6 8 turn 15°, + and − zoom, . frame the selection.
- **Wheel pan:** Ctrl + wheel pans sideways, Shift + wheel pans up and down.

Options, for each preset:

- **Orbit around:** the view centre, the selection, or the point under the cursor.
- **Zoom to the mouse position.**
- **Emulate 3-button mouse:** Alt + left drag navigates.
- **Emulate number pad:** the number row does the number-pad views.

Change one option and the preset shows **Custom**. The view keys do nothing while you type in the command line.
