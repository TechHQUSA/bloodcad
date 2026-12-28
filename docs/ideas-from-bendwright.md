# Ideas from the Bendwright chats

Found on 2026-12-28 by a search of the owner's old chats. The owner's words are quoted. "State" is the state in BloodCAD today.
Sources: the Bendwright chat of 2026-10-22 to 2026-11-12; the EasyCad chat of 2026-09-21; the pasted specification "Photo to Gridfinity bins" (a copy is at `~/Documents/Coding projects/flex-cad/docs/inputs/2026-10-25-photo-to-gridfinity-spec-from-spoolfarm.md`).

## Maker and print tools

| Idea | The owner's words | State |
|---|---|---|
| Picture to Gridfinity cutouts | "picture to gridfinity cutouts"; the pasted specification | Not built. The specification has: a photo on A4, Letter, A3 or Tabloid paper; corner detection and perspective correction; a tracer; warnings (camera too close, paper cut off, low contrast); an outline editor; a tool library in mm; a drag layout that snaps to the grid; bin size from the tools; clearance 1.0 mm, depth 20 mm, finger holes, top chamfer, text label, contrast insert; bed splitting; bodies per colour in the 3MF |
| Supports as fins or wedges | "auto generate fins that slate3d popularized"; "when I say fins, I mean supports for 3d printing"; "auto support generation using wedges" | Not built |
| Fins that save filament | "Fins should not be solid, to save on filament."; "webbed fins more precise" | Not built |
| Overhang check with paint | "We will need to auto-calculate to ensure overhangs are properly supported and have a paint mode for those the auto misses" | Half: the print check finds overhangs (`pc_overhang_map_at`). No paint mode |
| Print settings per model type | "I would like to be able to set my infil percent, surface print style based on the type of model I'm printing." | Not built (a slicer's job today) |
| Texture skins | "Texturing skins such as bumpmesh does https://bumpmesh.com/"; "meshbump mapping" | Not built |
| Magnet holes with the magnet body | "Mangnetholes would be a great feature, add a magnet and it generates the mag body and hold/pocket for the size you choose." | Built |
| Cables, wires, flexible joints | "They also have nodes and flexible joints. such as cables/wires and a joystick that can be manipulated within its design and based on its joint."; "collision body, bend radius, and sag" | Not built |
| Enclosures for electronics | "What would be best for designing say 3d printed devices for meshtashic devices with wires for the board, battery, gps and speakers?" | Not built as a tool. The STEP assembly import (in work) is the first part |

## Mesh and scan

| Idea | The owner's words | State |
|---|---|---|
| Scan mesh to solid | "3d scan mesh to solid" | Not built |
| Reverse engineering | "Plus assembly, reverse engineering, and 3d scan imports -> reverse engineer automatically. Ai powered option as well." | Not built. `infer_faces` finds planes and cylinders in a mesh: a start |
| Assemblies | the same sentence | Import with placements is in work. No group node, no mates |

## Window and controls

| Idea | The owner's words | State |
|---|---|---|
| Move and resize like Plasticity | "Will this provide us the ability to move, resize in 3d space like plasticity?" | Half: Move, Rotate, Scale, Push/Pull exist. No one 3D gizmo |
| Keyboard first | "i like keyboard driven, with the search and quick popup." | Half: the command list with search exists. Quiet stage 2 makes it the bottom line |
| The roll-back bar | "The history bar from onshape \"rollbar\" is great to go back and edit something earlier" | Built (history marker); goes into the feature tree of the parametric request |
| Edit an old sketch | "I need to be able to go back and edit a sketch and have it resolve the new extrud" | Built |
| The look | "I prefer the look UX of plasticity more than shaper3d"; "Onshape has a great ux" | In the Quiet design |
| Animation and rendering | "Animation Studio & ray traced renderer. fast"; "My goal is a complete and thorough rendering app, materials, nurbs if possible" | Half: photo mode exists (its speed is in work), NURBS stage 1 is built. No animation |

## The goal

"The Goal is to create an opensource Plasticity CAD program. Support for Mac and Linux/Windows. NPU/GPU acceleration."

## Ideas that conflict with the product rule (no cloud, no accounts, no telemetry)

The owner decides these; none is built.
- Settings from the crowd: "Perhaps we should crowdsource settings for prints?"; "Should be voting and percentages to help weed out good vs bad and moderation from admin."; "We will use cloudflare, our goto".
- "Send to Spoolfarm" with an API token, and an optional hosted tracing model with a key (both in the photo specification).

## Not found

The search found no words of the owner about hinges, snap fits, print in place, heat-set inserts, dovetails, knurls, lithophanes, kerf or box joints for this program. The desktop app's own chat store could not be read (binary), and about 430 deep transcript files were not searched.

## Added by the owner on 2026-12-28

"ah yes, animation studio, living hinges, ect. to compete with the big cad programs. Nobody else offers that in a easy to create and use package that is open source and free. Onshape has a cool mate feature."

| Idea | What it means here | Builds on |
|---|---|---|
| Mates, as in Onshape | One mate between two parts, placed on a point of each (a "mate connector"), with a kind: fastened, revolute, slider, cylindrical, planar, ball. Drag a part and it moves only as the mate allows | The group node for assemblies; face and edge references (`FRef`, `ERef`) |
| Animation studio | Key frames on mate values, camera and visibility; an exploded view; a turntable; export as a film or pictures through the photo mode | Mates; the smooth camera of the small wins; the photo mode |
| Living hinges | A hinge tool for printed parts: a thin web with the right thickness for the material, with a bend relief and a check of the bend radius; also print-in-place hinges with clearance from the printer profile | `MaterialProfile`, the print check |
| "ect.": the maker joints | Snap fits, heat-set insert holes, dovetails, with sizes from tables and clearance from the printer profile | `fasteners.blood`, `thread.blood` |

The position the owner names: easy to create and use, open source and free, with tools the big programs keep for paid tiers.
