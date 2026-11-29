# Software Design Roadmap

Enterprise Edition should support a full career in non-gaming software. A small studio can ship a focused desktop product, a specialist can sell development tools to other companies, and a larger firm can build networked and hosted products. This roadmap covers that catalog and the shared software systems that games and hardware also use. Game genres and hardware manufacturing have their own design work. Review their software dependencies, platform support, and unlocks here. [Project Direction](Project%20Direction.md)

## Starting decisions

- Enterprise Edition owns its programming language and IDE designs. Language choice should affect what a project can build. IDE capabilities should matter to the work that uses them, such as debugging, profiling, or testing.
- A fresh company should be able to ship a basic software project with the tools available in its era. Introduce specialized tool dependencies when the player chooses work that uses those tools. Verify that an affordable supplier or another usable route exists when a dependency becomes mandatory.
- Tool Quality Inc is a candidate for a separate, opt-in mode through its existing dependency slots. Balance the standalone software first. Test what Tool Quality Inc adds before deciding whether the mode needs a bridge or overlap adjustments.
- Use the vanilla product and market maps as the baseline. Review MegaMod Data, ModernInc, and Software Expansion for catalog and progression ideas. Review Babylonian, Tool Quality Inc, and Software Expansion Internal-Tools for toolchain mechanics. Keep comparison notes and playtest evidence in `Resources/Research` and third-party reference files in `Resources/Mods/References`. Record our product decisions in `Design`.

## Catalog review order

Start with the pilot below. The remaining rows are a discussion queue. Pick what belongs in the first release once the pilot shows how much scope we can support and balance.

| Review | Software families and decisions |
| --- | --- |
| 1. Toolchain and business software pilot | Start with Programming Language, IDE, Accounting Software, and Database Software. Use an existing computer OS to test tool supply, licensing, desktop software, and a database-backed upgrade. |
| 2. Business and office software | Review vanilla Office Software, then accounting extensions, reporting, inventory, logistics, and customer management. Decide where a focused app can compete within an existing market and which products warrant separate buyers and rivals. |
| 3. Developer tools and creative software | Expand the language and IDE paths. Review version control, build automation, testing, and frameworks. Review 2D, 3D, and audio tools before considering standalone video editing or CAD. Identify the downstream products or teams each tool serves. |
| 4. System and network software | Review computer and server platform support, utilities, security, backup, networking, and virtualization. Check OS technology and installed-base requirements before adding dependents. |
| 5. Web and hosted software | Review browsers, web publishing, communications, collaboration, and hosted business services. Test the step from local to networked to hosted products, including server demand, support, pricing, and recurring revenue where applicable. |
| 6. Contracts, add-ons, and shared systems | Map the retail catalog against contract work, the digital storefront, and plausible add-ons. Review the tools and platforms that games and hardware will share. |

## How to review a software family

1. **Start with the player’s job.** List the customers, the problem they pay to solve, and the earliest viable release. Compare vanilla and the reference mods to see which choices would be new to our catalog and where products would overlap.
2. **Choose where it belongs.** Use a new product type when it supports a distinct market and a viable series of releases. Use a category when it needs its own market, suppliers, or progression within a related type. Use a feature branch for builds that should still compete in the same market. Consider an add-on for a capability sold after launch, a contract for single-client work, and an in-house tool for a capability used by the developer’s own teams.
3. **Draw the product tree.** Sketch a starter release, at least one meaningful alternative, and the next generation. Record era, target customers, required core, optional branches, team skills, research, OS support, tool suppliers, and operating costs where applicable. Connect tools to the features they enable. Check that required dependencies have a workable release order for the player and AI.
4. **Select features that change a choice.** Give a feature its own slot when it changes the target market, staffing or development effort, compatibility, operating costs, or the sequel path. For a first pass, try 6–8 selectable features for a starter business product and 12–16 over its mature line. Try 8–10 at launch and 18–24 across eras for flagship tools. Budget for a focused starter release to use only part of the pool. Revise these ranges from playtests.
5. **Record the decision.** Mark each candidate as prototype, later release, or dropped. Record the reason and the gameplay question to test next. Promote prototype results into the family’s design notes once we settle the direction.

Use one row per candidate feature during a review. Carry forward fields only where they affect the design.

| Feature | Customer or workflow | Era and prerequisite | Development or operating cost | Choice to test |
| --- | --- | --- | --- | --- |
| Multi-user accounting | Teams that share a ledger | Networked branch with a compatible database | Additional development, licensing, and support | Can the small-business desktop edition and multi-user edition each earn their place at comparable scope? |

## First milestone

Design and playtest a thin path through the first four products before expanding the catalog:

1. Ship a basic Accounting product with the starter toolchain. Compare two builds with similar development effort, such as one focused on invoicing and one focused on reporting.
2. Design an in-house or market-facing language and IDE. Check whether buying from a rival and developing a tool internally are both credible choices for different company stages.
3. Ship a Database product and use it to build a multi-user Accounting release. Check the downstream effect of tool availability, supported technology, team skills, and licensing costs. Keep the basic desktop route viable after the new branch unlocks.
4. Use the same scenario with Tool Quality Inc enabled. Check whether its grades explain the choice between two viable releases of a tool. Measure speed, quality, and bugs where effects overlap. Use the result to decide if ordinary dependencies are enough for the optional mode.

The pilot is ready to expand when a fresh company can complete the path, rival suppliers appear when needed, and the specialist and broader builds have credible reasons to exist. Test the branch and supplier behavior in a later-era start as well. Use those results to agree on the first release’s product list, then implement and validate one approved family at a time.

## Inventory Software

One retail category, Inventory Management, serves Purchasing, Stock Control, and Fulfillment. The 1980 desktop product needs a Computer OS and a local stock ledger. Compare a purchasing build with Purchase orders, Reorder alerts, and Stocktake reconciliation against a fulfillment build with Bin locations, Pick lists, and Backorder queue. Lot tracking provides another Stock Control option.

The required Stock records group includes a delimited export of dated movements by item and location. Shared Warehouse opens in 1990 on a Network-capable Computer OS with a Server Database license. Stock reservations and Warehouse transfers are independent choices in that branch. Keep routing and dispatch for the logistics review.

## Contact Management Software

One retail category serves Organization, Follow-up, and Mailing. The 1980 desktop product stores people and organizations in a local directory on a Computer OS. The Follow-up build uses Contact groups, Interaction history, and Follow-up reminders. The Mailing build uses Contact import and export, Saved mailing filters, and Address labels. Duplicate review gives the Organization audience a separate choice.

Shared Contacts opens in 1990 on a Network-capable Computer OS with a Server Database license. Contact ownership, Team follow-up queue, and Change history are independent options. Review deal stages, forecasting, support tickets, and marketing automation during the CRM review.

## Business Reporting Software

One retail category serves Finance, Operations, and Customer Activity. The 1980 desktop product imports delimited data, maps columns, and saves and prints reports. It can work with financial exports, dated stock movements, or contact activity when those columns are present. The Month-end Review build uses Period comparisons, Variance columns, and Cross-file lookups. The Stock Review build uses Stock movement summaries, Stock aging, and Cross-file lookups. Interaction summaries and Follow-up coverage give Customer Activity its own options. File-based reporting requires no source app license.

Shared Reporting opens in 1990 on a Network-capable Computer OS with one Server Database license. The branch reads from database views and offers Scheduled snapshots and Shared report templates independently. Revisit named live connectors, dashboards, and drill-down after the shared branch earns a place in the market.

## Logistics Software

Dispatch Management is one retail category for Dispatch, Route Planning, and Delivery Control. The 1980 desktop product records shipments and imports or prints a dispatch manifest. Its dispatch build uses Vehicle and driver scheduling, Load planning, and Failed delivery queue. Its route build uses Multi-stop route planning, Delivery windows, and Mileage estimates. Proof of delivery register adds a delivery control choice.

Inventory's Pick lists offers manifest export with order references, item codes, and packed quantities. The existing stock movement export can help reconcile dispatch records with warehouse movements. Shared Dispatch opens in 1990 and uses a Network-capable Computer OS with one Server Database license. Its optional Shared dispatch board and Warehouse handoff queue cover coordination on the dispatch side while Inventory owns stock adjustments.

Vanilla Logistics Application remains a single-client contract for custom jobs. Its command-line core, optional interface, and 1985 Database management unlock keep their original paths and require no retail or database license.

## Version Control Software

Local Revision Control opens in 1980. Team Repository opens in 1990 on a Network-capable Computer OS. Both offer retail and in-house development, with four shared options and three category-specific ones. Local options cover folder snapshots, generated-file exclusions, and portable archives. Team options cover branch and merge, checkout locks, and repository permissions. Revisit distributed repositories, hosted services, and code review as later products.

The IDE's optional Repository integration opens in 1990 and licenses a Team Repository for Change browser and Merge conflict editor. Compiler integration continues to license a Programming Language independently. The stock SCM server slot still supplies development load through the game's existing server simulation, regardless of retail and IDE tool licenses.

## Build Automation

Local Build Runner opens in 1980 for retail and in-house development. It runs saved recipes against local files. Build targets, Clean rebuilds, and Portable recipes are local options. Both categories offer Dependency ordering, Incremental builds, Build logs, and Versioned outputs.

Team Build Server opens in 1990 and queues jobs against named revisions on a Network-capable Computer OS. It requires one Team Repository license. Revision-triggered builds, Parallel workers, and Artifact retention are team options. Recipes call external compilers and can be launched from an IDE's existing Repeatable build commands. The IDE keeps its independent compiler and repository licenses. Review test gates and deployment pipelines in later releases.

## Software Testing

Local Test Runner opens in 1980 for retail and in-house development. It runs local checks and returns a pass or fail status that a build recipe or an IDE's Repeatable build commands can use. Both categories offer Test fixtures, Parameterized tests, Regression suites, and Failure reports. Local options add Expected output comparisons, Failed-test reruns, and Portable test packs.

Team Test Server opens in 1990 on a Network-capable Computer OS. It queues tests against specific builds from a licensed Team Build Server. Run on build completion, Parallel test jobs, and Result history are team options. The toolchain runs from Team Repository to Team Build Server to Team Test Server. Review coverage instrumentation, release gates, and changes to stock beta bug fixing in a later release.

## Framework SDK

Systems SDK and Desktop Application SDK are available from a 1980 start for retail and in-house development. Each requires one Programming Language license that caps System technology at design time and during automatic rival updates. The shared options are Project scaffolds, Configuration loading, Diagnostic logging, and API version checks. Systems SDK adds Service lifecycle, Resource pools, and Local process messaging. Desktop Application SDK adds Reusable form controls, Data binding, and Input validation.

Scaffolds produce starter projects for the IDE's Project files and Repeatable build commands. The IDE's existing compiler and repository licenses are independent. Each SDK category can create and reuse the game's native frameworks within its own category, with the stock effort, technology caps, and royalties. An SDK's Programming Language license is still required when it reuses a native framework.

## 2D Editor

Pixel Art and Print Layout are builds in the stock 2D Editor market. Both are available from a 1980 start on Computer OS. Pixel Art targets Drawing with Palette editing, Tile preview, and Sprite-sheet export. Print Layout targets Design with Alignment guides, Reusable symbols, and Print area and scale. Selection transforms is available to either build. The stock Levels and curves and Image effects continue to serve Retouching.

Both builds can supply the native 2D Editor license for Office Software, Audio Tool, and games. Review adjustment layers, batch processing, and color management for a later retouching build. Review SDK licensing with a future plugin or scripting workflow.

## 3D Editor

Asset Modeling and Animation are builds in the stock 3D Editor market. Both unlock in 1985 on a 3D-capable Computer OS. Low-polygon mesh editing, Texture mapping, and Object library serve Modeling. Keyframe timeline, Animation clips, and Camera paths serve Animation. Scene export can be selected for either build. Path tracing and Particles continue to serve Rendering. Review lighting rigs, material previews, and render passes for a later Rendering build.

Either editor can supply the existing 3D Editor license for a game's optional 3D Graphics group. The licensed product caps the game's 3D technology. A game with 3D Graphics off still uses its stock 2D and audio tools.

## Audio Tool

Music Sequencer and Sound Editing are builds in the stock Audio Tool market from a 1980 start on Computer OS. Pattern sequencing, Tempo maps, and Instrument layering serve Composing. Waveform trimming, Take management, and Level normalization serve Recording and Mixing. Clip export is available to both builds. Stock Channel mixer and EQ and compression serve Mixing. Review automation lanes and routing for a later mixing build.

Both builds license a 2D Editor for Interface and can supply the game's Audio Tool license. The 2D Editor caps the tool's Interface technology. The Audio Tool caps a game's Audio technology, while the game selects its own 2D Editor for 2D Graphics.

## Video Editor

Assembly and Finishing compete in one Video Editing market from 1990 on Computer OS. Timeline editing imports, trims, and orders footage, preserves source audio, and exports the cut. Assembly uses Shot bins, Ripple edits, and Edit decision list export. Timecode markers serve either build.

Finishing combines Title cards and Layered overlays with Audio fades. Titles and overlays licenses a 2D Editor. Soundtrack editing licenses an Audio Tool for separate dialogue, music, and effects clips. Optional 3D compositing licenses a 3D Editor and requires every target OS to support 3D. It adds 3D layer transforms and Animated scene tracks. Each license caps its matching specialization. Review multicam, color grading, and background rendering for later versions.

## Backup Software

Local Backup opens in 1980 in a single Backup market on Computer OS. The local core copies files to another drive or removable media and restores them from a catalog. Folder selection, Scheduled copies, Version retention, and Selective restore serve Personal Files and Workstation Recovery.

Network Backup opens as an optional branch in 1990. Workstation backup jobs, Shared storage targets, and Failed-job queue serve Fleet Backup. Every targeted Computer OS must support Network. Both builds use the game's ordinary development and sales flow and require zero tool licenses. Rival backup specialists prefer compatible OS releases when starting their first network build.

## Implementation and playtesting

- **Implement in dependency order.** Add the data for the core products, AI suppliers, and first consumers together. Implement code where a confirmed gameplay choice needs it. Keep product and feature identifiers stable once they appear in supported saves. Make changes to existing products with explicit checks for their dependent tools, add-ons, contracts, and sequels.
- **Play through the lifecycle.** For each approved family, exercise design, release, support, updates or sequels, and add-ons where offered. Compare a focused and broader build at similar effort. Record what the player chose and why, reach and sales against rivals, the time and cost to ship, and any recurring server or support burden. Check that buying or making a tool affects the intended work.
- **Check the full catalog across eras.** Run standalone saves from the earliest, middle, and latest supported starts. Check project availability, platform reach, rival releases, tool supply, contracts, unlock transitions, and save/reload. Watch for empty markets, dependency dead ends, a universally dominant build, and slowdowns as the catalog grows. Exercise older saves within the declared compatibility scope. Repeat the relevant scenarios with any optional integration we plan to support.

## Release criteria

- [ ] Every approved product has a reason to exist, a viable audience, a release path, and a tested relationship to its tools and platforms. Remaining candidates have an explicit disposition.
- [ ] The full standalone catalog loads, and relevant projects, feature branches, contracts, sequels, and add-ons work through normal play. Required tools are obtainable when players and rivals need them.
- [ ] The catalog supports a viable small-studio start, a specialist company that can sell tools or business software, and larger products whose development and operating costs fit their markets.
- [ ] Supported start eras, save behavior, and any advertised optional mode have been playtested. Release notes state the supported setup and any save requirements.
- [ ] The release package contains the authorized project files and any required third-party notices. Reference mods and playtest files remain under `Resources`.
