# Enterprise Edition Cabinet Runs

Compile with `Build-CabinetRuns.ps1`, using the game installation as `-GamePath` and a DLL filename as `-OutputPath`. Put the DLL in the game's `DLLMods/Enterprise Edition Cabinet Runs` folder and enable it at the main menu. Install the corresponding Enterprise Edition Kitchens and Office furniture packages in `Furniture`.

Matching cabinets join when placed one tile apart in a straight line in the same room, facing the same way and at the same height. The worktop, cabinet shell and plinth render as continuous pieces. Upper cabinets join independently of the floor run. Right-click a member and choose **Select cabinet run** to use the stock **Move** or **Duplicate** commands across the run.

The room and furniture save data stay in the game's native format. Each cabinet keeps its own cost, collision, door detail, finish and worktop or wall mount. The companion rebuilds joins from the current placement and finish when a save loads or the layout changes. With the companion disabled, cabinets render individually.
