using System;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string Editor3DType = "3D Editor";
        private const string AudioToolType = "Audio Tool";
        private const string GameSoftwareType = "Game";
        private const string Rival3DGameProject = "Pilot Rival 3D Adventure";
        private const string GameWithout3DProject = "Pilot Adventure with 3D Off";
        private static readonly string[] EditorBuildNames = { "Pixel Art", "Print Layout" };
        private static readonly string[][] EditorBuildOptions =
        {
            new[] { "Palette editing", "Tile preview", "Sprite-sheet export", "Selection transforms" },
            new[] { "Alignment guides", "Reusable symbols", "Print area and scale", "Selection transforms" }
        };
        private static readonly string[] Editor3DBuildNames = { "Asset Modeling", "Animation" };
        private static readonly string[][] Editor3DBuildOptions =
        {
            new[] { "Low-polygon mesh editing", "Texture mapping", "Object library", "Scene export" },
            new[] { "Keyframe timeline", "Animation clips", "Camera paths", "Scene export" }
        };
        private static readonly string[] Game3DOptions = { "Advanced HUD", "Shadows", "Cutscenes" };

        private SoftwareType ActivateEditorFeatures(string sourcePath)
        {
            return ActivateStockSoftwareExtension(sourcePath, "Enterprise Edition 2D Editor",
                "EnterpriseEdition.Editor2D.EditorFeatures", EditorType, 7);
        }

        private SoftwareType Activate3DEditorFeatures(string sourcePath)
        {
            return ActivateStockSoftwareExtension(sourcePath, "Enterprise Edition 3D Editor",
                "EnterpriseEdition.Editor3D.Editor3DFeatures", Editor3DType, 7);
        }

        private static void VerifyCreativeEditors(MarketSimulation market, SoftwareType stock2D, SoftwareType stock3D, bool reload)
        {
            var editor = market.SoftwareTypes[EditorType];
            var editor3D = market.SoftwareTypes[Editor3DType];
            Require(!editor.Modded && editor.Categories.Keys.SequenceEqual(stock2D.Categories.Keys) &&
                editor.SubMarkets.SequenceEqual(new[] { "Drawing", "Design", "Retouching" }) && editor.SupportsOS("Computer") && editor.InHouse,
                "the expanded 2D Editor retains its stock market, platforms, and in-house path");
            RequireStockEditorFeatures(editor, stock2D, 7);
            Require(!editor3D.Modded && editor3D.Categories.Keys.SequenceEqual(stock3D.Categories.Keys) &&
                editor3D.SubMarkets.SequenceEqual(new[] { "Modeling", "Rendering", "Animation" }) && editor3D.SupportsOS("Computer") && editor3D.InHouse,
                "the expanded 3D Editor retains its stock market, platform, and in-house path");
            RequireStockEditorFeatures(editor3D, stock3D, 7);
            Require(!editor3D.IsUnlocked(84) && editor3D.IsUnlocked(85), "3D Editor keeps its stock 1985 unlock");
            var additions = EditorBuildOptions.SelectMany(options => options).Distinct().Select(option => editor.Features[option]).ToArray();
            Require(additions.All(feature => feature is SubFeature && feature.Spec == "2D" && feature.Level == 1 && feature.IsUnlocked(80)),
                "all seven new choices are available under stock 2D graphics at a 1980 start");
            var additions3D = Editor3DBuildOptions.SelectMany(options => options).Distinct().Select(option => editor3D.Features[option]).ToArray();
            Require(additions3D.All(feature => feature is SubFeature && feature.Spec == "3D" && feature.Level == 1 && feature.IsUnlocked(85)),
                "all seven new choices use the stock 3D graphics group at the 1985 editor unlock");
            Debug.Log(Prefix + "CREATIVE 2D options=" + additions.Length + " stockFeatures=" + stock2D.Features.Count +
                " 3DOptions=" + additions3D.Length + " 3DStockFeatures=" + stock3D.Features.Count);

            if (SDateTime.Now().RealYear >= 1990) Verify3DEditorBuilds(market, reload);
            else
            {
                Require(market.GetAllProducts(archived: true).All(product => !Is3DComputerOS(product) && product.Type != editor3D),
                    "Computer OS 3D support and 3D Editors are still locked in 1980");
                VerifyEditorBuilds(market, reload);
            }
        }

        private static void RequireStockEditorFeatures(SoftwareType editor, SoftwareType baseline, int additions)
        {
            var stock = editor.Features.Values.Take(baseline.Features.Count).ToArray();
            Require(editor.Features.Count == baseline.Features.Count + additions && stock.Select(feature => feature.Name).SequenceEqual(baseline.Features.Keys) &&
                stock.Select(feature => feature.ID).SequenceEqual(Enumerable.Range(1, stock.Length).Select(id => (uint)id)),
                editor.Name + " retains the installed game's feature names, order, and IDs");
        }

        private static string CreativeProjectName(string build, string product) => "Pilot " + build + " " + product;

        private static void VerifyEditorBuilds(MarketSimulation market, bool reload)
        {
            var builds = EditorBuildNames.Select(name => CreativeProjectName(name, "Editor")).ToArray();
            var offices = EditorBuildNames.Select(name => CreativeProjectName(name, "Office")).ToArray();
            var audio = EditorBuildNames.Select(name => CreativeProjectName(name, "Audio")).ToArray();
            var games = EditorBuildNames.Select(name => CreativeProjectName(name, "Adventure")).ToArray();
            var names = builds.Concat(offices).Concat(audio).Concat(games).ToArray();
            var products = GameSettings.Instance.MyCompany.Products;

            if (!reload)
            {
                var designs = builds.Select((name, index) => QueueCreativeDesign(EditorType, "Default", name, EditorBuildOptions[index])).ToArray();
                Require(Math.Abs(designs[0].DevTime - designs[1].DevTime) <= 1f && designs[0].OSs.SequenceEqual(designs[1].OSs),
                    "the two editor builds have comparable effort and target the same Computer OS");
                Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture, "CREATIVE effort pixelArt={0:F2} printLayout={1:F2} osId={2}",
                    designs[0].DevTime, designs[1].DevTime, designs[0].OSs[0].ID));
                var workstation = BuildTestWorkstation(out _);
                DevelopPilotProjects(designs, workstation: workstation);
                var consumers = builds.SelectMany((name, index) =>
                {
                    var editor = products.Single(product => product.Name == name);
                    return new[]
                    {
                        QueueCreativeDesign(OfficeType, "Default", offices[index], new[] { "Auto page layout", "Paragraph styles" }, tools: new[] { editor }),
                        QueueCreativeDesign(AudioToolType, "Default", audio[index], new[] { "Multi-track editing", "Synthesizer" }, tools: new[] { editor })
                    };
                }).ToArray();
                DevelopPilotProjects(consumers, workstation: workstation);
                var gameDesigns = builds.Select((name, index) => QueueCreativeDesign(GameSoftwareType, "Adventure", games[index],
                    new[] { "Advanced HUD" }, tools: new[] { products.Single(product => product.Name == name),
                        products.Single(product => product.Name == audio[index]) })).ToArray();
                DevelopPilotProjects(gameDesigns, workstation: workstation);
                SellPilotReleases(market, names, physicalCopies: 100000);
            }

            for (int i = 0; i < builds.Length; i++)
            {
                var editor = products.Single(product => product.Name == builds[i]);
                Require(editor.Type.Name == EditorType && editor.Category.Name == "Default" && !editor.InHouse && !editor.GetTools().Any() &&
                    editor.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(EditorBuildOptions[i]) &&
                    editor.Submarkets[i] == editor.Submarkets.Max() && editor.GetOSs().All(os => os.Category.Name == "Computer"),
                    editor.Name + " shipped the chosen features for its intended audience without a required tool");
                var office = products.Single(product => product.Name == offices[i]);
                var audioTool = products.Single(product => product.Name == audio[i]);
                var game = products.Single(product => product.Name == games[i]);
                RequireCreativeLicense(office, editor, "2D");
                RequireCreativeLicense(audioTool, editor, "2D");
                RequireCreativeLicense(game, editor, "2D");
                RequireCreativeLicense(game, audioTool, "Audio");
                Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture, "CREATIVE audience {0} drawing={1:P0} design={2:P0} retouching={3:P0}",
                    EditorBuildNames[i], editor.Submarkets[0], editor.Submarkets[1], editor.Submarkets[2]));
            }
            LogPaidSales(names);
        }

        private static SoftwareProduct VerifyRival3DEditorSupply(MarketSimulation market)
        {
            var releases = market.GetAllProducts(archived: false).ToArray();
            var rivalEditors = releases.Where(IsPublicRival3DEditor).ToArray();
            int supportedSystems = releases.Count(Is3DComputerOS);
            int laterComputerOSs = releases.Count(product => product.Type.Name == "Operating System" &&
                product.Category.Name == "Computer" && !product.InHouse && product.Release.RealYear >= 1985);
            var history = market.GetAllProducts(archived: true).OrderBy(product => product.Release.ToInt()).ToArray();
            var firstPlatform = history.FirstOrDefault(Is3DComputerOS);
            var firstEditor = history.FirstOrDefault(IsPublicRival3DEditor);
            Debug.Log(Prefix + "CREATIVE 1990 rival3DEditors=" + rivalEditors.Length + " computerOSsWith3D=" + supportedSystems +
                " computerOSsReleasedSince1985=" + laterComputerOSs + " newest3DResearch=" + market.TechLevels["3D"].Last().ActualYear +
                " first3DComputerOS=" + (firstPlatform == null ? "none" : firstPlatform.Release.ToCompactString()) +
                " firstRival3DEditor=" + (firstEditor == null ? "none" : firstEditor.Release.ToCompactString()));
            Require(supportedSystems > 0, "the 1990 market has a public Computer OS with 3D support");
            Require(rivalEditors.Length > 0, "the 1990 market has a public rival 3D Editor to license");
            Require(rivalEditors.All(editor => editor.TechLevels["3D"].ActualYear >= 1985),
                "the rival 3D Editor releases support at least the 1985 technology baseline");
            var unlock = new SDateTime(1985);
            Require(firstPlatform != null && firstPlatform.Release >= unlock && firstPlatform.Release.RealYear <= 1986,
                "the first Computer OS with 3D support ships in 1985 or 1986");
            Require(firstEditor != null && firstEditor.Release >= firstPlatform.Release && firstEditor.Release.RealYear <= 1986,
                "the first rival 3D Editor ships after its platform by the end of 1986");
            Debug.Log(Prefix + "CREATIVE timing osMonthsAfterUnlock=" + SDateTime.GetMonthsFlat(unlock, firstPlatform.Release) +
                " editorMonthsAfterUnlock=" + SDateTime.GetMonthsFlat(unlock, firstEditor.Release) +
                " editorMonthsAfterOS=" + SDateTime.GetMonthsFlat(firstPlatform.Release, firstEditor.Release));
            return rivalEditors[0];
        }

        private static void Verify3DEditorBuilds(MarketSimulation market, bool reload)
        {
            var rivalEditor = VerifyRival3DEditorSupply(market);
            var editors = Editor3DBuildNames.Select(name => CreativeProjectName(name, "3D Editor")).ToArray();
            var games = Editor3DBuildNames.Select(name => CreativeProjectName(name, "Adventure")).ToArray();
            var names = editors.Concat(games).Concat(new[] { Rival3DGameProject, GameWithout3DProject }).ToArray();
            var company = GameSettings.Instance.MyCompany;
            var gameCategory = market.SoftwareTypes[GameSoftwareType].Categories["Adventure"];
            var available = market.GetLatestTech("3D", SDateTime.Now(), gameCategory, company);
            if (!reload)
            {
                var editorTech = market.TechLevels["3D"].LastOrDefault(tech => tech.Year < available.Year);
                Require(editorTech != null, "the pilot can use a lower editor technology to exercise the game license cap");
                var designs = editors.Select((name, index) => QueueCreativeDesign(Editor3DType, "Default", name,
                    Editor3DBuildOptions[index], "3D", graphicsTech: editorTech)).ToArray();
                Require(Math.Abs(designs[0].DevTime - designs[1].DevTime) <= 1f && designs[0].OSs.SequenceEqual(designs[1].OSs) &&
                    designs.All(design => design.TechLevels["3D"] == editorTech),
                    "both 3D editors are matched for effort, Computer OS, and selected technology");
                Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                    "CREATIVE 3D effort modeling={0:F2} animation={1:F2} osId={2} editorTech={3} gameTechAvailable={4}",
                    designs[0].DevTime, designs[1].DevTime, designs[0].OSs[0].ID, editorTech.ActualYear, available.ActualYear));
                var workstation = BuildTestWorkstation(out _);
                DevelopPilotProjects(designs, workstation: workstation);
                var modeling = company.Products.Single(product => product.Name == editors[0]);
                var animation = company.Products.Single(product => product.Name == editors[1]);
                var gameDesigns = new[]
                {
                    Queue3DAdventure(games[0], modeling, available),
                    Queue3DAdventure(games[1], animation, available),
                    QueueCreativeDesign(GameSoftwareType, "Adventure", Rival3DGameProject, Game3DOptions, "3D", tools: new[] { rivalEditor }),
                    QueueAdventureWith3DOff(modeling)
                };
                DevelopPilotProjects(gameDesigns, workstation: workstation);
                SellPilotReleases(market, names, physicalCopies: 100000);
            }

            var releasedEditors = editors.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            Require(releasedEditors[0].GetOSs().SequenceEqual(releasedEditors[1].GetOSs()), "both editors retain the same target OSs");
            for (int i = 0; i < releasedEditors.Length; i++)
            {
                var editor = releasedEditors[i];
                var game = company.Products.Single(product => product.Name == games[i]);
                Require(editor.Type.Name == Editor3DType && editor.Category.Name == "Default" && !editor.InHouse && !editor.GetTools().Any() &&
                    editor.GetOSs().Any() && editor.GetOSs().All(Is3DComputerOS) && editor.Submarkets[i * 2] == editor.Submarkets.Max() &&
                    editor.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(Editor3DBuildOptions[i]),
                    editor.Name + " retains its options, audience, and 3D-capable Computer OS");
                Require(game.GetOSs().Any() && game.GetOSs().All(Is3DComputerOS) &&
                    game.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(Game3DOptions) &&
                    game.TechLevels["3D"].Year == editor.TechLevels["3D"].Year && editor.TechLevels["3D"].Year < available.Year,
                    game.Name + " retains the shared feature scope and the binding 3D Editor cap");
                RequireCreativeLicense(game, editor, "3D");
                Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                    "CREATIVE 3D audience {0} modeling={1:P0} rendering={2:P0} animation={3:P0}",
                    Editor3DBuildNames[i], editor.Submarkets[0], editor.Submarkets[1], editor.Submarkets[2]));
            }

            var rivalGame = company.Products.Single(product => product.Name == Rival3DGameProject);
            var rivalLicense = rivalGame.GetTools().Single(tool => tool.Item1.Type.Name == Editor3DType).Item1;
            Require(IsPublicRival3DEditor(rivalLicense), "the Adventure release licensed its 3D Editor from a rival");
            RequireCreativeLicense(rivalGame, rivalLicense, "3D");
            var without3D = company.Products.Single(product => product.Name == GameWithout3DProject);
            Require(without3D.GetOSs().Any() && without3D.GetOSs().All(Is3DComputerOS) &&
                without3D.Features.All(feature => feature.Spec != "3D") && !without3D.TechLevels.ContainsKey("3D") &&
                without3D.GetTools().All(tool => tool.Item1.Type.Name != Editor3DType),
                "turning off 3D Graphics drops the 3D Editor license on a 3D-capable platform");
            Debug.Log(Prefix + "TOOL " + GameWithout3DProject + " 3DGraphics=false editor3DLicense=false");

            foreach (string name in games.Concat(new[] { Rival3DGameProject, GameWithout3DProject }))
            {
                var game = company.Products.Single(product => product.Name == name);
                RequireCreativeLicense(game, game.GetTools().Single(tool => tool.Item1.Type.Name == EditorType).Item1, "2D");
                RequireCreativeLicense(game, game.GetTools().Single(tool => tool.Item1.Type.Name == AudioToolType).Item1, "Audio");
            }
            LogPaidSales(names);
        }

        private static DesignDocument Queue3DAdventure(string name, SoftwareProduct editor, TechLevel available)
        {
            var design = OpenCreativeDesign(GameSoftwareType, "Adventure", Game3DOptions, "3D");
            PickCreativeTool(design, name, editor);
            ExerciseCreativeTechnologyCap(design, name, editor, "3D", available);
            return QueuePreparedCreativeDesign(design, name, Game3DOptions);
        }

        private static void ExerciseCreativeTechnologyCap(DesignDocumentWindow design, string name, SoftwareProduct tool,
            string spec, TechLevel available)
        {
            var card = design.FeatureCards.Single(candidate => candidate.Feature.Spec == spec);
            string limitingTool = null;
            var cap = design.GetCategory().GetTechLimit(card.Feature, design.GetNeeds(), null, ref limitingTool, available);
            Require(cap == tool.TechLevels[spec] && cap.Year < available.Year,
                name + " is capped by " + tool.Name + " below the available " + spec + " technology");
            card.ChangeTech(cap);
            card.ChangeTech(up: true);
            Require(card.Tech == cap, name + " cannot raise " + spec + " technology beyond its licensed tool");
        }

        private static DesignDocument QueueAdventureWith3DOff(SoftwareProduct editor)
        {
            var design = OpenCreativeDesign(GameSoftwareType, "Adventure", Game3DOptions, "3D");
            PickCreativeTool(design, GameWithout3DProject, editor);
            design.FeatureCards.Single(card => card.Feature.Spec == "3D").MainToggle.isOn = false;
            Require(!design.GetNeeds().ContainsKey(Editor3DType) && design.GetFeatures().All(option => option.Spec != "3D"),
                "the design drops its selected editor when 3D Graphics is turned off");
            return QueuePreparedCreativeDesign(design, GameWithout3DProject, new[] { "Advanced HUD" });
        }

        private static bool Is3DComputerOS(SoftwareProduct product)
        {
            return product.Type.Name == "Operating System" && product.Category.Name == "Computer" && !product.InHouse &&
                product.TechLevels.ContainsKey("3D") && product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == "3D");
        }

        private static bool IsPublicRival3DEditor(SoftwareProduct product)
        {
            return product.Type.Name == Editor3DType && !product.InHouse && !product.DevCompany.Player &&
                product.TechLevels.ContainsKey("3D") && product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == "3D") &&
                product.GetOSs().Any() && product.GetOSs().All(Is3DComputerOS);
        }

        private static DesignDocument QueueCreativeDesign(string type, string category, string name, string[] options,
            string osSpecialization = null, TechLevel graphicsTech = null, params SoftwareProduct[] tools)
        {
            var design = OpenCreativeDesign(type, category, options, osSpecialization);
            if (graphicsTech != null) design.FeatureCards.Single(card => card.Feature.Spec == "3D").ChangeTech(graphicsTech);
            foreach (var tool in tools) PickCreativeTool(design, name, tool);
            return QueuePreparedCreativeDesign(design, name, options);
        }

        private static DesignDocumentWindow OpenCreativeDesign(string type, string category, string[] options, string osSpecialization)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(type, category);
            SelectPilotComputerOS(design, needsNetwork: false, extraSpec: osSpecialization);
            SelectOnlyFeatures(design, options);
            return design;
        }

        private static void PickCreativeTool(DesignDocumentWindow design, string name, SoftwareProduct tool)
        {
            Require(ChoosePublicTool(design, tool.Type.Name, product => product == tool, includePlayer: true) == tool &&
                design.GetNeeds().TryGetValue(tool.Type.Name, out var selected) && selected == tool,
                name + " accepts " + tool.Name + " in the native license picker");
        }

        private static DesignDocument QueuePreparedCreativeDesign(DesignDocumentWindow design, string name, string[] options)
        {
            Require(options.All(option => design.GetFeatures().Any(feature => feature.Name == option)), name + " keeps its selected features");
            design.ProductName.text = name;
            design.AutoBalanceSubmarkets();
            design.SelectDefaultPrice();
            RequireValidDesign(design);
            design.DevelopNow(null, instaDevelop: false);
            return GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>().Single(project => project.SoftwareName == name);
        }

        private static void RequireCreativeLicense(SoftwareProduct consumer, SoftwareProduct supplier, string spec)
        {
            var licenses = consumer.GetTools().Where(tool => tool.Item1.Type == supplier.Type).ToArray();
            Require(licenses.Length == 1 && licenses[0].Item1 == supplier &&
                consumer.TechLevels[spec].Year <= supplier.TechLevels[spec].Year,
                consumer.Name + " retains the expected " + supplier.Type.Name + " license and its " + spec + " technology cap");
            Debug.Log(Prefix + "TOOL " + consumer.Name + " supplier=" + supplier.Name + " id=" + supplier.ID +
                " spec=" + spec + " tech=" + consumer.TechLevels[spec].ActualYear + " supplierTech=" + supplier.TechLevels[spec].ActualYear);
        }
    }
}
