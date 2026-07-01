# Island Virtual Office (WorkAdventure map)

A cozy island office map for WorkAdventure, generated programmatically in Tiled `.tmj` format.

![preview](preview.png)

## What is inside

* **Meeting Room** (top left): auto joins a Jitsi video call (`Meeting Room`) for everyone inside. Whiteboard, windows, long table with 8 chairs.
* **Desk Room** (top right): 5 pods with 4 individual workstations each, so 20 desks total (desk, chair and computer per person). The whole room is a **silent zone**, which means proximity chat is disabled there so people can focus. Remove the `silent` property from the `silentDeskRoom` area if you do not want this.
* **Kitchen** (bottom right): counter with appliances and 5 round one-on-one tables (2 seats each). Each table is its own private Jitsi room (`Cafe-1` to `Cafe-5`), triggered by pressing SPACE while standing at the table.
* **Waiting Room / Lounge** (bottom left): two sofa corners, bookshelf, plants. Players spawn here, right inside the entrance.
* **Outside**: gardens with trees, bushes, rocks and flowers all around the building, a cobblestone path to a small pier, a rowboat, ducks and water lilies, and the sea surrounding the whole island.

## How to deploy (GitHub Pages, free)

1. Create a new **public** GitHub repository and push the contents of this folder (`map.tmj`, `tilesets/`, `preview.png`).
2. In the repo, go to **Settings > Pages** and enable GitHub Pages from the `main` branch, root folder.
3. Wait for the page to build, then confirm the raw file is reachable at:
   `https://YOUR_USER.github.io/YOUR_REPO/map.tmj`
4. Open the map in WorkAdventure:
   `https://play.workadventu.re/_/global/YOUR_USER.github.io/YOUR_REPO/map.tmj`

Alternatively, use the official [map starter kit](https://github.com/workadventure/map-starter-kit) and replace its map with this one, or upload the folder to your self hosted WorkAdventure instance.

Any static host works (Cloudflare Pages included), as long as the `.tmj` and the `tilesets/` folder keep the same relative structure and the host serves the files with permissive CORS (GitHub Pages does).

## How to customize

Open `map.tmj` in the [Tiled editor](https://www.mapeditor.org/) (free). Useful layers and objects:

* `start` layer: tiles where players spawn.
* `collisions` layer: uses the red WA_Special_Zones tile, add or remove to change where players can walk.
* `floorLayer` object layer: contains the Jitsi areas, the silent zone and their properties.
* `above1` / `above2`: content drawn above players (tree crowns, table top edges).

## Credits

Tilesets by [WorkAdventure](https://workadventu.re), licensed CC-BY-SA 3.0 (see `LICENSE.assets`). The map itself is derived from the WorkAdventure map starter kit assets and is shared under the same CC-BY-SA 3.0 license.
