using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using Tyd;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string SportsLog = "EE SPORTS PILOT ";
        private const string GameType = "Game";
        private const string OperatingSystem = "Operating System";
        private const string Sports = "Sports";
        private const string ConsoleCategory = "Console";
        private const string SecondController = "Second controller port";
        private const string SaveStorage = "Persistent save storage";
        private const string TwinConsole = "Pilot Full Console Twin";
        private const string CouchPlay = "Local two-player";
        private const string Season = "Season mode";
        private static readonly string[] ArcadeBuild = { "Simplified controls", CouchPlay, "Knockout cups" };
        private static readonly string[] SimBuild = { "Detailed rules", "Rosters and tactics", Season };
        private static readonly string[] SharedSportsFeatures =
        {
            "Smarter CPU opponents", "Practice mode", "Expanded teams and venues", "Match statistics"
        };
        private static readonly string[] ConsoleModels =
        {
            "Pilot Base Console", "Pilot Two-Port Console", "Pilot Save Console", "Pilot Full Console"
        };
        private static readonly string[] SportsReleases =
        {
            "Pilot PC Arcade", "Pilot Console Arcade", "Pilot PC Sim", "Pilot Console Sim"
        };

        public static void BeginSportsPilot()
        {
            string[] args = Environment.GetCommandLineArgs();
            if (started || !args.Contains("-ee-sports-pilot")) return;
            started = true;
            var host = new GameObject("Enterprise Edition Sports pilot");
            DontDestroyOnLoad(host);
            var probe = host.AddComponent<SoftwarePilotProbe>();
            probe.StartCoroutine(Guard(RunSportsPilot(args)));
        }

        public static bool MeetsSportsRequirements(SoftwareProduct target, IList<FeatureBase> features)
        {
            if (target.Category.Name != ConsoleCategory) return true;

            foreach (FeatureBase feature in features)
            {
                if (feature.Software != GameType) continue;
                if ((feature.Name == CouchPlay || feature.Name == LocalCoop) && !HasFeature(target, SecondController)) return false;
                if ((feature.Name == Season || feature.Name == Careers || feature.Name == PlayerDevelopment) &&
                    !HasFeature(target, SaveStorage)) return false;
                if (feature.Name == AnimatedMatch && !HasFeature(target, EnhancedGraphics)) return false;
            }
            return true;
        }

        public static void FilterSportsDesignPicker(DesignDocumentWindow design)
        {
            if (design.SelectedType.Name != GameType || design.GetCategory().Name != Sports) return;
            ProductWindow picker = HUD.Instance.GetProductWindow("DesignDoc");
            picker.CheckSupport(design.GetTechLevelDict(all: false), null, design.GetFeatures().ToArray());
            picker.ApplyFilters();
        }

        public static void RemoveIncompatibleSportsTargets(DesignDocumentWindow design)
        {
            if (design.DisableFeatureUpdate || design.SelectedType.Name != GameType || design.GetCategory().Name != Sports)
                return;

            var features = design.GetFeatures();
            foreach (SoftwareProduct platform in design.GetOSs())
                if (!MeetsSportsRequirements(platform, features)) design.OSList.Items.Remove(platform);
        }

        private static bool HasFeature(SoftwareProduct product, string name)
        {
            return product.Features.Any(feature => feature.Name == name);
        }

        private static IEnumerator RunSportsPilot(string[] args)
        {
            yield return new WaitForSecondsRealtime(1f);
            const int year = 1980;
            string scenario = RequiredArgument(args, "-ee-sports-scenario");
            bool sequelScenario = scenario == "SequelMarket";
            bool enhancedReleaseScenario = scenario == "EnhancedReleaseMarket";
            bool portScenario = scenario == "PortMarket" || enhancedReleaseScenario;
            bool reload = args.Contains("-ee-sports-reload");
            bool sharedConsole = args.Contains("-ee-sports-shared-console");
            bool matchedConsoles = args.Contains("-ee-sports-matched-consoles");
            bool createBaseline = args.Contains("-ee-sports-create-baseline");
            string saveName = RequiredArgument(args, "-ee-sports-save");
            string savePath = Path.Combine(SaveGameManager.SaveFolder, saveName + ".sav");
            string baselineName = args.Contains("-ee-sports-baseline") ? RequiredArgument(args, "-ee-sports-baseline") : null;
            bool fromBaseline = !reload && baselineName != null;
            string sourceSave = args.Contains("-ee-sports-source-save") ? RequiredArgument(args, "-ee-sports-source-save") : null;
            bool fromSource = sourceSave != null && (createBaseline || ((sequelScenario || enhancedReleaseScenario) && !reload));
            string companyName = sourceSave == null ? (baselineName ?? saveName) : Path.GetFileNameWithoutExtension(sourceSave);
            string packagePath = RequiredArgument(args, "-ee-sports-data");

            foreach (ModPackage other in GameData.ModPackages)
                other.Enabled = false;
            GameData.InitializeNow();
            SoftwareType osType = GameData.GetSoftwareType(OperatingSystem);
            SoftwareCategory console = osType.Categories[ConsoleCategory];
            var recipe = (TydTable)TydFromText.ParseOne(File.ReadAllText(Path.Combine(packagePath, "Console Manufacturing.tyd")));
            osType.Categories[ConsoleCategory] = new SoftwareCategory(osType, console, null, null, null, new Manufacturing(recipe, packagePath));

            SoftwareType gameType = GameData.GetSoftwareType(GameType);
            AddPilotFeatures(packagePath, "Sports", gameType);
            AddPilotFeatures(packagePath, "Console", osType);
            if (sequelScenario) AddPilotFeatures(packagePath, "Sports Sequels", gameType);
            if (portScenario) AddPilotFeatures(packagePath, "Enhanced Console", osType);
            if (enhancedReleaseScenario) AddPilotFeatures(packagePath, "Enhanced Sports", gameType);

            if (reload || fromBaseline || fromSource)
            {
                string inputPath = fromSource ? sourceSave :
                    (fromBaseline ? Path.Combine(SaveGameManager.SaveFolder, baselineName + ".sav") : savePath);
                Require(File.Exists(inputPath), "the Sports input save exists before loading");
                var save = SaveGame.LoadGame(inputPath, build: false, canWrite: false);
                Require(SaveGameManager.LoadGame(save, null, default(SDateTime), backup: false,
                    company: true, building: true, editMode: false), "the game accepted the Sports save");
            }
            else
            {
                Require(!File.Exists(savePath), "the Sports test company name is unique");
                yield return SceneManager.LoadSceneAsync("Customization");
                yield return null;
                ActorCustomization setup = ActorCustomization.Instance;
                Require(setup != null, "the company setup loaded");
                setup.Year.SelectedItem = year;
                Require(setup.GetStartYear() == year, "the company setup selected 1980");
                GameData.CompanyName = saveName;
                GameData.StartingMoney = 500000;
                GameData.SelectedDifficulty = DifficultyValues.GetDifficulty("Beginner");
                GameData.ActiveYear = year - 1900;
                GameData.Environment = GameData.EnvironmentType.Rural;
                GameData.IntroDone = true;
                GameSettings.DaysPerMonth = 1;
                GameData.CompanyLogo = SDFCreator.SerializeTree(setup.Logo);
                GameData.Founders = setup.GenerateActors();
                yield return SceneManager.LoadSceneAsync("MainScene");
            }

            float deadline = Time.realtimeSinceStartup + 75f;
            while (SelectorController.Instance == null || !SelectorController.Instance.DoneLoading ||
                   GameSettings.Instance == null || GameSettings.Instance.PreSimActive)
            {
                Require(Time.realtimeSinceStartup < deadline, "the playable Sports company loaded before the deadline");
                yield return null;
            }
            GameSettings.GameSpeed = 0;
            Company company = GameSettings.Instance.MyCompany;
            bool expectedCompany = sequelScenario || portScenario ? company.Name.StartsWith("EE Sports Pilot ", StringComparison.Ordinal) :
                company.Name == companyName;
            int expectedYear = year + ((sequelScenario || portScenario) && reload ? 1 : 0);
            Require(SDateTime.Now().RealYear == expectedYear && expectedCompany,
                "the expected 1980 Sports company loaded");

            MarketSimulation market = MarketSimulation.Active;
            VerifySportsCatalog(market);
            SoftwareProduct pc = market.GetAllProducts(archived: false)
                .Where(product => product.Type.Name == OperatingSystem && product.Category.Name == "Computer" && product.Userbase > 0)
                .OrderByDescending(product => product.Userbase).First();
            SoftwareType os = market.SoftwareTypes[OperatingSystem];
            SoftwareProduct[] consoles = reload || fromBaseline || fromSource
                ? ConsoleModels.Select(name => market.GetAllProducts(archived: false).Single(product => product.Name == name)).ToArray()
                : SeedConsoles(market, os, pc);
            VerifyConsoleRecipes(consoles);
            SoftwareProduct fullConsole = consoles[3];
            if (portScenario)
            {
                ConfigurePortConsoleCatalog(packagePath, os, fullConsole.Category, recipe);
                SoftwareProduct nextConsole = market.GetAllProducts(archived: false)
                    .SingleOrDefault(product => product.Name == NextConsoleName);
                if (nextConsole == null && createBaseline) nextConsole = StageNextConsole(market, fullConsole);
                Require(nextConsole != null, "the market has an enhanced-2D console");
                bool establishedRivals = args.Contains("-ee-sports-established-rivals");
                if (createBaseline && establishedRivals) StageSportsRivals(market, nextConsole);
                bool portGames = args.Contains("-ee-sports-run-ports");
                if (enhancedReleaseScenario)
                {
                    SoftwareType liveSports = market.SoftwareTypes[GameType];
                    if (!liveSports.Features.ContainsKey(AnimatedMatch))
                        AddPilotFeatures(packagePath, "Enhanced Sports", liveSports, appendToSave: true);
                    bool matchAwareness = args.Contains("-ee-sports-match-arcade-awareness");
                    RunEnhancedSportsMarket(market, fullConsole, nextConsole, portGames, matchAwareness, reload);
                }
                else
                    RunSportsPortMarket(market, fullConsole, nextConsole, portGames, establishedRivals, createBaseline, reload);
                if (!reload)
                    foreach (object step in WriteSportsSave(saveName, savePath)) yield return step;
                Debug.Log(SportsLog + (createBaseline ? "BASELINE PASS" : (reload ? "RELOAD PASS" : "SAVE PASS")));
                yield break;
            }

            if (sequelScenario)
            {
                SoftwareType liveSports = market.SoftwareTypes[GameType];
                if (!liveSports.Features.ContainsKey(LocalCoop))
                    AddPilotFeatures(packagePath, "Sports Sequels", liveSports, appendToSave: true);
                bool originalsOnly = args.Contains("-ee-sports-originals-only");
                bool standalone = args.Contains("-ee-sports-standalone");
                RunSportsSequelMarket(market, fullConsole, originalsOnly, standalone, reload);
                if (!reload)
                    foreach (object step in WriteSportsSave(saveName, savePath)) yield return step;
                Debug.Log(SportsLog + (reload ? "RELOAD PASS" : "SAVE PASS"));
                yield break;
            }

            SoftwareProduct twin = null;
            if (matchedConsoles)
            {
                twin = createBaseline ? AddConsoleTwin(market, fullConsole) :
                    market.GetAllProducts(archived: false).Single(product => product.Name == TwinConsole);
            }

            if (createBaseline || fromBaseline)
            {
                Require(!GameSettings.Instance.MyCompany.Products.Any(product => SportsReleases.Contains(product.Name)),
                    "the baseline precedes all four Sports releases");
                Require(consoles.All(model => model.Userbase == pc.Userbase),
                    "the PC and all four console models have equal starting reach");
                if (twin != null) VerifyMatchedConsoles(market, fullConsole, twin);
                SDateTime date = SDateTime.Now();
                Debug.Log(SportsLog + "BASELINE year=" + date.RealYear + " month=" + date.Month + " day=" + date.Day +
                    " pc=" + pc.Name + " pcId=" + pc.ID + " usersPerPlatform=" + pc.Userbase +
                    " consoleIds=" + string.Join(",", consoles.Select(model => model.ID)) +
                    (twin == null ? "" : "," + twin.ID));
                if (createBaseline)
                {
                    foreach (object step in WriteSportsSave(saveName, savePath)) yield return step;
                    Debug.Log(SportsLog + "BASELINE PASS");
                    yield break;
                }

                SeedSportsRandom(market, 1980);
            }

            if (scenario == "Compatibility")
            {
                VerifyLaunchMatrix(pc, consoles);
                Debug.Log(SportsLog + "COMPATIBILITY PASS");
                yield break;
            }

            Require(scenario == "Market", "the Sports test scenario is Market");
            SoftwareProduct arcadeConsole = sharedConsole || twin != null ? fullConsole : consoles[1];
            SoftwareProduct simConsole = sharedConsole ? fullConsole : (twin ?? consoles[2]);
            if (reload)
                pc = GameSettings.Instance.MyCompany.Products.Single(product => product.Name == SportsReleases[0]).GetOSs().Single();
            Require(pc.Category.Name == "Computer", "the Sports comparison uses a PC");
            var targets = new[] { pc, arcadeConsole, pc, simConsole };
            Debug.Log(SportsLog + "MARKET TARGETS pc=" + pc.Name + " arcadeConsole=" + arcadeConsole.Name +
                " simConsole=" + simConsole.Name + " sharedConsole=" + sharedConsole);
            if (!reload)
            {
                float[] budgets =
                {
                    QueueSportsDesign(SportsReleases[0], ArcadeBuild, pc),
                    QueueSportsDesign(SportsReleases[1], ArcadeBuild, arcadeConsole),
                    QueueSportsDesign(SportsReleases[2], SimBuild, pc),
                    QueueSportsDesign(SportsReleases[3], SimBuild, simConsole)
                };
                Require(budgets.All(budget => Math.Abs(budget - budgets[0]) < 0.01f),
                    "the arcade and sim designs used equal nominal feature budgets");
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), SportsReleases);
            }

            VerifySportsReleases(consoles, targets, twin);
            Debug.Log(SportsLog + (reload ? "RELOAD PASS" : "MARKET PASS"));
            if (reload) yield break;

            foreach (object step in WriteSportsSave(saveName, savePath)) yield return step;
            Debug.Log(SportsLog + "SAVE PASS");
        }

        private static void SeedSportsRandom(MarketSimulation market, int seed)
        {
            market.Random = new System.Random(seed);
            UnityEngine.Random.InitState(seed + 1);
            var threadRandom = typeof(SafeRandom).GetField("_rnd", BindingFlags.NonPublic | BindingFlags.Static);
            Require(threadRandom != null, "the game exposes its thread-local random stream");
            threadRandom.SetValue(null, new System.Random(seed + 2));
        }

        private static SoftwareProduct AddConsoleTwin(MarketSimulation market, SoftwareProduct source)
        {
            Require(source.UnitSum == 0 && source.Sequel == null && source.SequelTo == null && source.Framework == null &&
                !source.GetOSs().Any() && !source.GetTools().Any(), "the baseline contains the original seeded full console");
            var twin = new SoftwareProduct(TwinConsole, source.Type.ID, source.Category.ID, new uint[0],
                source.RandomFactor, source.GetRealAwareness(), source.CodeProgress, source.ArtProgress,
                source.CodeQuality, source.ArtQuality, source.Quality.ToArray(), source.CreativityScore,
                source.Price, source.SubscriptionBased, source.Submarkets.ToArray(), source.DevStart, source.Release,
                source.Bugss, source.InHouse, source.DevCompany.ID, 0, source.SequelBonus, market.GetID(),
                source.Features.Select(feature => feature.ID).ToArray(),
                source.TechLevels.ToDictionary(tech => tech.Key, tech => tech.Value.Year),
                source.Followers, 0, source.FrameworkRoyalty, new Dictionary<uint, float>(), source.HardwareDesign.ToArray());
            twin.Userbase = source.Userbase;
            twin.LastSale = source.LastSale;
            twin.LastSaleUpdate = source.LastSaleUpdate;
            twin.ChangePhysicalCopiesDirectly(source.PhysicalCopies);
            source.DevCompany.Products.Add(twin);
            market.AddProduct(twin, mock: false);

            foreach (SoftwareProduct rival in market.GetAllProducts(archived: false)
                .Where(product => product.Type.OSSpecific && product.HasOS(source)))
            {
                rival.AddOS(twin);
                if (!rival.DevCompany.Player) market.RegisterOSSupport(rival.Category, twin);
            }
            return twin;
        }

        private static void VerifyMatchedConsoles(MarketSimulation market, SoftwareProduct source, SoftwareProduct twin)
        {
            Require(twin.ID != source.ID && source.Category == twin.Category && source.DevCompany == twin.DevCompany &&
                source.Features.SequenceEqual(twin.Features) && HasFeature(twin, SecondController) && HasFeature(twin, SaveStorage) &&
                source.TechLevels.Count == twin.TechLevels.Count && source.TechLevels.All(tech =>
                    twin.TechLevels.TryGetValue(tech.Key, out TechLevel other) && tech.Value.Year == other.Year) &&
                source.HardwareDesign.SequenceEqual(twin.HardwareDesign) && source.Price == twin.Price &&
                source.Userbase == twin.Userbase && source.PhysicalCopies == twin.PhysicalCopies &&
                source.RandomFactor == twin.RandomFactor && source.RealQuality == twin.RealQuality &&
                source.Quality.SequenceEqual(twin.Quality) && source.Submarkets.SequenceEqual(twin.Submarkets) &&
                source.GetRealAwareness() == twin.GetRealAwareness() && source.Followers == twin.Followers &&
                source.Release == twin.Release && source.LastSale == twin.LastSale && source.LastSaleUpdate == twin.LastSaleUpdate,
                "the matched full consoles have identical hardware, audience, release state, and market ratings");

            var catalog = market.GetAllProducts(archived: false).Where(product => product.Type.OSSpecific).ToArray();
            Require(catalog.All(product => product.HasOS(source) == product.HasOS(twin)),
                "the matched full consoles have the same starting software catalog");
            Debug.Log(SportsLog + "MATCHED CONSOLES ids=" + source.ID + "," + twin.ID +
                " usersEach=" + source.Userbase + " titlesEach=" + catalog.Count(product => product.HasOS(source)));
        }

        private static IEnumerable WriteSportsSave(string saveName, string savePath)
        {
            Require(!File.Exists(savePath), "the Sports output save is unique");
            var testSave = SaveGame.CreateSave(saveName, GameReader.NewLoadMode.Full, readOnly: false);
            Require(testSave.SaveNow(false, false, false, GameReader.NewLoadMode.Full), "the Sports company accepted the save request");
            float deadline = Time.realtimeSinceStartup + 15f;
            while (!SaveReady(savePath))
            {
                Require(Time.realtimeSinceStartup < deadline, "the Sports save finished writing");
                yield return null;
            }
        }

        private static void AddPilotFeatures(string fixturePath, string file, SoftwareType target, bool appendToSave = false)
        {
            string path = Path.Combine(fixturePath, "SoftwareTypes", file + ".tyd");
            var additions = new SoftwareTypeOverride((TydCollection)TydFromText.ParseOne(File.ReadAllText(path)), fixturePath);
            Require(additions.Name == target.Name && additions.Features.All(feature => feature is SubFeature &&
                !target.Features.ContainsKey(feature.Name) &&
                target.Features.Values.OfType<SpecFeature>().Any(group => group.Spec == feature.Spec)),
                "the staged features extend existing groups in " + target.Name);
            uint nextId = appendToSave ? target.Features.Values.Max(feature => feature.ID) + 1 : 0;
            foreach (FeatureBase feature in additions.Features)
            {
                if (appendToSave) feature.ID = nextId++;
                target.Features.Add(feature.Name, feature);
            }
            if (appendToSave)
            {
                // Full saves restore their own feature catalog. Keep existing IDs and let lookups see the additions.
                var featureCache = typeof(SoftwareType).GetField("_featCache", BindingFlags.NonPublic | BindingFlags.Instance);
                Require(featureCache != null, "the game exposes its feature ID cache");
                featureCache.SetValue(target, null);
            }
        }

        private static void VerifySportsCatalog(MarketSimulation market)
        {
            SoftwareType game = market.SoftwareTypes[GameType];
            var names = SharedSportsFeatures.Concat(ArcadeBuild).Concat(SimBuild).ToArray();
            Require(names.All(name => game.Features[name].IsUnlocked(80) &&
                game.Features[name].SoftwareCategories.Keys.SequenceEqual(new[] { Sports })),
                "the ten pilot choices are available in 1980 and scoped to Sports");
            SoftwareType os = market.SoftwareTypes[OperatingSystem];
            Require(os.Categories[ConsoleCategory].Hardware && os.AddOns.ContainsKey("Joystick"),
                "the home-console market retains its separate joystick add-on");
            foreach (string name in new[] { SecondController, SaveStorage })
                Require(os.Features[name].IsUnlocked(80) &&
                    os.Features[name].SoftwareCategories.Keys.SequenceEqual(new[] { ConsoleCategory }),
                    name + " is an optional 1980 feature specific to Console");
        }

        private static SoftwareProduct[] SeedConsoles(MarketSimulation market, SoftwareType os, SoftwareProduct pc)
        {
            SoftwareCategory category = os.Categories[ConsoleCategory];
            var core = os.Features.Values.Where(feature => feature.IsForced(ConsoleCategory) &&
                feature.IsUnlocked(80) && (feature.SoftwareCategories == null || feature.SoftwareCategories.ContainsKey(ConsoleCategory)))
                .ToArray();
            SDateTime date = SDateTime.Now();
            var techs = core.Select(feature => feature.Spec).Distinct().ToDictionary(spec => spec,
                spec => market.GetLatestTech(spec, date, category, pc.DevCompany));
            Require(techs.ContainsKey("System") && techs.ContainsKey("2D") && techs.ContainsKey("Audio") &&
                techs.ContainsKey("Hardware") && techs.Values.All(tech => tech != null),
                "the 1980 home console supports stock 2D, audio, and controller hardware");
            Debug.Log(SportsLog + "SEED pc=" + pc.Name + " installedUsersPerPlatform=" + pc.Userbase);

            var result = new SoftwareProduct[ConsoleModels.Length];
            for (int index = 0; index < result.Length; index++)
            {
                var features = core.ToList();
                if ((index & 1) != 0) features.Add(os.Features[SecondController]);
                if ((index & 2) != 0) features.Add(os.Features[SaveStorage]);
                byte[] appearance = HardwareDesignInstance.GenerateRandomDesign(category.Manufacturing, null, null, null, features, null);
                var platform = new SoftwareProduct(ConsoleModels[index], os, category, null, 0.8, 0.8, 0.8, 0.8,
                    new[] { 0.8, 0.8, 0.8 }, 1, category.IdealPrice, false, category.SubmarketEq, date, date, 0, false,
                    pc.DevCompany, null, market.GetID(), 0.0, features.ToArray(), new Dictionary<string, TechLevel>(techs),
                    null, 0, null, 0, new Dictionary<SoftwareProduct, float>(), hardwareDesign: appearance);
                platform.Userbase = pc.Userbase;
                pc.DevCompany.Products.Add(platform);
                market.AddProduct(platform, mock: false);
                result[index] = platform;
            }
            return result;
        }

        private static void VerifyConsoleRecipes(SoftwareProduct[] consoles)
        {
            float[] expectedCosts = { 50, 54, 58, 62 };
            for (int index = 0; index < consoles.Length; index++)
            {
                SoftwareProduct model = consoles[index];
                Require(HasFeature(model, SecondController) == ((index & 1) != 0) &&
                    HasFeature(model, SaveStorage) == ((index & 2) != 0), model.Name + " keeps its selected hardware features");
                Manufacturing recipe = model.Category.Manufacturing;
                recipe.GetProcessInfo(model.Features, null, out float cost, out _, out int inputs);
                Require(Math.Abs(cost - expectedCosts[index]) < 0.01f, model.Name + " has its expected printed part cost");
                foreach (HardwareComponent component in recipe.Components.Where(part => part.DependsOn != null))
                    Require(((inputs & component.Mask) != 0) == HasFeature(model, component.DependsOn),
                        model.Name + " only prints " + component.Name + " when selected");
                Debug.Log(SportsLog + "BOM " + model.Name + " printedCost=" + cost.ToString("F2", CultureInfo.InvariantCulture));
            }
        }

        private static void VerifyLaunchMatrix(SoftwareProduct pc, SoftwareProduct[] consoles)
        {
            string[][] builds =
            {
                new[] { "Simplified controls", "Knockout cups" },
                ArcadeBuild,
                new[] { "Detailed rules", "Rosters and tactics" },
                SimBuild,
                new[] { CouchPlay, Season }
            };
            int[] requiredHardware = { 0, 1, 0, 2, 3 };
            var design = HUD.Instance.docWindow;
            for (int index = 0; index < builds.Length; index++)
            {
                OpenSportsDesign(design, builds[index]);
                ProductWindow picker = OpenSportsPicker(design);
                var platforms = picker.ProductList.ActualItems.OfType<SoftwareProduct>().ToArray();
                Require(platforms.Contains(pc), "the known PC is eligible for " + string.Join(", ", builds[index]));
                for (int model = 0; model < consoles.Length; model++)
                {
                    bool expected = (model & requiredHardware[index]) == requiredHardware[index];
                    Require(SoftwareType.OSDependenciesMet(consoles[model], design.GetFeatures()) == expected &&
                        platforms.Contains(consoles[model]) == expected,
                        "compatibility check and native launch picker agree for " + consoles[model].Name + " and " + string.Join(", ", builds[index]));
                }
                picker.Window.Close();
                design.Window.Close();
                Debug.Log(SportsLog + "LAUNCH " + string.Join(", ", builds[index]) +
                    " targets=" + string.Join(", ", platforms.Where(target => target == pc || consoles.Contains(target)).Select(target => target.Name)));
            }

            OpenSportsDesign(design, builds[0]);
            SelectSportsTarget(design, consoles[0]);
            SelectFeature(design, CouchPlay);
            Require(!design.GetOSs().Contains(consoles[0]) && design.GetFeatures().Any(feature => feature.Name == CouchPlay),
                "adding local two-player after selecting a base console removes the incompatible target and keeps the feature");
            design.Window.Close();
        }

        private static float QueueSportsDesign(string name, string[] choices, SoftwareProduct target)
        {
            var design = HUD.Instance.docWindow;
            OpenSportsDesign(design, choices);
            SelectSportsTarget(design, target);
            var features = design.GetFeatures();
            Require(choices.All(choice => features.Any(feature => feature.Name == choice)),
                "the Sports design kept all three choices after adding " + target.Name);
            Require(features.OfType<SubFeature>().Count() == choices.Length, "the Sports design selects exactly three optional features");
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            Debug.Log(SportsLog + "SCOPE " + name + " installedUsersAtDesign=" + target.Userbase);
            design.DevelopNow(null, instaDevelop: false);
            return features.Sum(feature => feature.DevTime);
        }

        private static void OpenSportsDesign(DesignDocumentWindow design, string[] choices)
        {
            design.ShowWith(GameType, Sports);
            if (design.CurrentPage == 0) design.ChangePage(1);
            ClearSportsTargets(design);
            SelectOnlyFeatures(design, choices);
            Require(choices.All(name => design.GetFeatures().Any(feature => feature.Name == name)),
                "the requested Sports feature choices are selectable");
        }

        private static ProductWindow OpenSportsPicker(DesignDocumentWindow design)
        {
            ClearSportsTargets(design);
            design.AddOS();
            return HUD.Instance.GetProductWindow("DesignDoc");
        }

        private static void ClearSportsTargets(DesignDocumentWindow design)
        {
            design.OSList.Selected.Clear();
            for (int index = 0; index < design.OSList.Items.Count; index++)
                if (design.OSList.Items[index] is SoftwareProduct) design.OSList.Selected.Add(index);
            design.RemoveOS();
        }

        private static void SelectSportsTarget(DesignDocumentWindow design, SoftwareProduct target, SoftwareProduct excludedTarget = null)
        {
            ProductWindow picker = OpenSportsPicker(design);
            Require(picker.ProductList.ActualItems.Contains(target), target.Name + " is available in the launch picker");
            if (excludedTarget != null)
                Require(!picker.ProductList.ActualItems.Contains(excludedTarget), excludedTarget.Name + " is incompatible with the selected features");
            picker.ProductList.Select(target, keepInView: false);
            Require(picker.ProductList.GetSelected<SoftwareProduct>().Contains(target), target.Name + " was selected");
            picker.PressOK();
            Require(design.GetOSs().SequenceEqual(new[] { target }), "the design targets only " + target.Name);
        }

        private static void VerifySportsReleases(SoftwareProduct[] consoles, SoftwareProduct[] targets, SoftwareProduct twin)
        {
            var products = GameSettings.Instance.MyCompany.Products;
            for (int index = 0; index < SportsReleases.Length; index++)
            {
                var product = products.Single(release => release.Name == SportsReleases[index]);
                var choices = index < 2 ? ArcadeBuild : SimBuild;
                SoftwareProduct platform = product.GetOSs().Single();
                Require(product.Type.Name == GameType && product.Category.Name == Sports &&
                    choices.All(choice => HasFeature(product, choice)) &&
                    platform == targets[index],
                    product.Name + " shipped with the expected Sports features and platform");
                Require(!product.GetTools().Any(tool => tool.Item1.Type.Name == LanguageType || tool.Item1.Type.Name == IdeType),
                    product.Name + " uses the stock toolchain");
                Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                    "RESULT {0} platform={1} designTime={2:F2} quality={3:F3} price={4:F2} reach={5} units={6} active={7}",
                    product.Name, platform.Name, product.DevTime, product.RealQuality, product.Price, product.GetReach(), product.UnitSum, product.Userbase));

                if (index % 2 == 0) VerifySportsPorts(product, consoles, index < 2 ? 1 : 2, twin);
            }
        }

        private static void VerifySportsPorts(SoftwareProduct product, SoftwareProduct[] consoles, int requiredHardware, SoftwareProduct twin)
        {
            ProductWindow.ShowPortWindow(product, _ => { });
            var picker = HUD.Instance.GetProductWindow("Port");
            var targets = picker.ProductList.ActualItems.OfType<SoftwareProduct>().ToArray();
            for (int model = 0; model < consoles.Length; model++)
                Require(targets.Contains(consoles[model]) == ((model & requiredHardware) == requiredHardware),
                    "the native port picker applies the released " + product.Name + " requirements to " + consoles[model].Name);
            if (twin != null)
                Require(targets.Contains(twin), "the native port picker includes the matched full console for " + product.Name);
            picker.Window.Close();
            var eligible = consoles.Where(targets.Contains).Select(target => target.Name);
            if (twin != null) eligible = eligible.Concat(new[] { twin.Name });
            Debug.Log(SportsLog + "PORT " + product.Name +
                " targets=" + string.Join(", ", eligible));
        }
    }
}
