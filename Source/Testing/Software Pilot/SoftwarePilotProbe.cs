using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe : MonoBehaviour
    {
        private const string Prefix = "EE SOFTWARE PILOT ";
        private const string FixtureType = "EE Software Pilot Fixture";
        private const string EditorType = "2D Editor";
        private const string LanguageType = "Programming Language";
        private const string IdeType = "IDE";
        private const string CompilerFeature = "Compiler integration";
        private const string BasicIdeProject = "Pilot Source Editor";
        private const string IntegratedIdeProject = "Pilot Integrated IDE";
        private const string SystemsProject = "Pilot Systems Language";
        private const string ApplicationProject = "Pilot Application Language";
        private static readonly string[] LifecycleProjects = { SystemsProject, ApplicationProject, BasicIdeProject, IntegratedIdeProject };
        private static bool started;

        public static void Begin()
        {
            string[] args = Environment.GetCommandLineArgs();
            if (started || !args.Contains("-ee-software-pilot")) return;
            started = true;
            var host = new GameObject("Enterprise Edition software pilot test");
            DontDestroyOnLoad(host);
            var probe = host.AddComponent<SoftwarePilotProbe>();
            probe.StartCoroutine(Guard(probe.Run(args)));
        }

        private static IEnumerator Guard(IEnumerator scenario)
        {
            using (scenario as IDisposable)
            {
                while (true)
                {
                    object step;
                    try
                    {
                        if (!scenario.MoveNext()) break;
                        step = scenario.Current;
                    }
                    catch (Exception error)
                    {
                        Debug.LogError(Prefix + "FAIL " + error);
                        Application.Quit(1);
                        yield break;
                    }
                    yield return step;
                }
            }
            Application.Quit(0);
        }

        private IEnumerator Run(string[] args)
        {
            yield return new WaitForSecondsRealtime(1f);
            string saveName = RequiredArgument(args, "-ee-pilot-save");
            int year = int.Parse(RequiredArgument(args, "-ee-pilot-year"));
            string packagePath = RequiredArgument(args, "-ee-pilot-data");
            string[] expected = File.ReadAllLines(RequiredArgument(args, "-ee-pilot-types"));
            bool reload = args.Contains("-ee-pilot-reload");
            bool lifecycle = args.Contains("-ee-pilot-lifecycle");
            bool officeScenario = args.Contains("-ee-pilot-office");
            bool editor2DScenario = args.Contains("-ee-pilot-editor-2d");
            bool audioToolScenario = args.Contains("-ee-pilot-audio-tool");
            bool videoEditorScenario = args.Contains("-ee-pilot-video-editor");
            bool videoReplay = args.Contains("-ee-pilot-video-replay");
            bool backupScenario = args.Contains("-ee-pilot-backup");
            bool accountingScenario = args.Contains("-ee-pilot-accounting");
            bool databaseScenario = args.Contains("-ee-pilot-database");
            bool inventoryScenario = args.Contains("-ee-pilot-inventory");
            bool contactsScenario = args.Contains("-ee-pilot-contacts");
            bool reportingScenario = args.Contains("-ee-pilot-reporting");
            bool logisticsScenario = args.Contains("-ee-pilot-logistics");
            bool versionControlScenario = args.Contains("-ee-pilot-version-control");
            bool buildAutomationScenario = args.Contains("-ee-pilot-build-automation");
            bool softwareTestingScenario = args.Contains("-ee-pilot-software-testing");
            bool frameworkSdkScenario = args.Contains("-ee-pilot-framework-sdk");
            int playableYear = year;
            string savePath = Path.Combine(SaveGameManager.SaveFolder, saveName + ".sav");

            foreach (ModPackage other in GameData.ModPackages)
                other.Enabled = false;
            var package = ModPackage.Load(packagePath);
            package.Enabled = true;
            GameData.ModPackages.Add(package);
            SoftwareType originalOffice = officeScenario || editor2DScenario
                ? ActivateOfficeFeatures(RequiredArgument(args, "-ee-pilot-office-source")) : null;
            SoftwareType stock3D = editor2DScenario || videoEditorScenario
                ? Activate3DEditorFeatures(RequiredArgument(args, "-ee-pilot-editor-3d-source")) : null;
            SoftwareType stock2D = editor2DScenario || audioToolScenario || videoEditorScenario
                ? ActivateEditorFeatures(RequiredArgument(args, "-ee-pilot-editor-2d-source")) : null;
            SoftwareType stockAudio = audioToolScenario || videoEditorScenario
                ? ActivateAudioToolFeatures(RequiredArgument(args, "-ee-pilot-audio-tool-source")) : null;
#if EE_DATABASE_MARKET
            if (databaseScenario || inventoryScenario || contactsScenario || reportingScenario || logisticsScenario || versionControlScenario ||
                buildAutomationScenario || softwareTestingScenario || frameworkSdkScenario || editor2DScenario || audioToolScenario || videoEditorScenario || backupScenario)
                gameObject.AddComponent<DatabaseMarket.DatabaseMarketBehaviour>().OnActivate();
#endif

            if (reload || videoReplay)
            {
                string input = videoReplay && !reload ? RequiredArgument(args, "-ee-pilot-video-replay-source") : savePath;
                Require(File.Exists(input), "the test save exists before reload");
                var save = SaveGame.LoadGame(input, build: false, canWrite: false);
                if (softwareTestingScenario && year >= 1990)
                {
                    playableYear = save.InGameTime.RealYear;
                    Require(playableYear >= year && playableYear <= year + 1, "the testing save is within the supplier and sales window");
                }
                Require(SaveGameManager.LoadGame(save, null, default(SDateTime), backup: false,
                    company: true, building: true, editMode: false), "the normal loader accepted the test save");
            }
            else
            {
                Require(!File.Exists(savePath), "the new run has a unique save name");
                yield return SceneManager.LoadSceneAsync("Customization");
                yield return null;
                ActorCustomization setup = ActorCustomization.Instance;
                Require(setup != null, "the new company setup loaded");
                setup.Year.SelectedItem = year;
                Require(setup.GetStartYear() == year, "the company's starting year was selected");
                // Start on an empty plot so batch mode does not wait on a building preview frame.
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

            float loadingDeadline = Time.realtimeSinceStartup + 75f;
            while (SelectorController.Instance == null || !SelectorController.Instance.DoneLoading ||
                   GameSettings.Instance == null || GameSettings.Instance.PreSimActive)
            {
                Require(Time.realtimeSinceStartup < loadingDeadline, "the playable company loaded before the deadline");
                yield return null;
            }
            GameSettings.GameSpeed = 0;
            Require(SDateTime.Now().RealYear == playableYear, "the playable company has the expected year");
            Require(GameSettings.Instance.MyCompany.Name == saveName, "the playable company has the test identity");

            MarketSimulation market = MarketSimulation.Active;
            foreach (string type in expected)
            {
                SoftwareType loaded;
                Require(market.SoftwareTypes.TryGetValue(type, out loaded) && loaded.Modded &&
                    loaded.ModName == package.ItemTitle && loaded.Features.Count > 0,
                    "the staged package supplied a populated software type named " + type);
                Debug.Log(Prefix + "CATALOG " + type + " features=" + loaded.Features.Count);
            }
            bool enterpriseTools = package.ItemTitle == "Enterprise Edition Software" &&
                expected.Contains(LanguageType) && expected.Contains(IdeType);
            Require(!lifecycle || enterpriseTools, "the lifecycle scenario requires the Enterprise Edition language and IDE package");
            if (officeScenario)
                VerifyOfficeSoftware(market, originalOffice, reload);
            else if (editor2DScenario)
                VerifyCreativeEditors(market, stock2D, stock3D, reload);
            else if (audioToolScenario)
                VerifyAudioToolBuilds(market, stockAudio, reload);
            else if (videoEditorScenario)
            {
                VerifyVideoEditorBuilds(market, reload || videoReplay);
                if (videoReplay) VerifyRivalVideoUpdates(market, reload);
            }
            else if (backupScenario)
                VerifyBackupSoftware(market, reload);
            else if (accountingScenario)
                VerifyDesktopAccounting(market, reload);
            else if (databaseScenario)
                VerifyDatabaseSoftware(market, reload);
            else if (inventoryScenario)
                VerifyInventorySoftware(market, reload);
            else if (contactsScenario)
                VerifyContactManagement(market, reload);
            else if (reportingScenario)
                VerifyBusinessReporting(market, reload);
            else if (logisticsScenario)
                VerifyLogisticsSoftware(market, reload);
            else if (versionControlScenario)
                VerifyVersionControl(market, reload);
            else if (buildAutomationScenario)
                VerifyBuildAutomation(market, reload);
            else if (softwareTestingScenario)
                VerifySoftwareTesting(market, reload);
            else if (frameworkSdkScenario)
                VerifyFrameworkSdk(market, reload);
            else if (enterpriseTools)
                VerifyDevelopmentTools(market, reload, lifecycle);
            VerifyEditorDependency(market.SoftwareTypes["Office Software"], market);
            if (expected.Contains(FixtureType))
            {
                var fixture = market.SoftwareTypes[FixtureType];
                Require(!fixture.IsUnlocked(99) && fixture.IsUnlocked(100), "the fixture unlocks in 2000");
                VerifyEditorDependency(fixture, market);
            }
            if (reload)
            {
                if (backupScenario) VerifyNaturalRivalBackup(market, year >= 1990);
                if (inventoryScenario && year >= 1990)
                    VerifyNaturalRivalSharedRelease(market, InventoryType, SharedWarehouse, "INVENTORY firstRivalWarehouse");
                if (contactsScenario && year >= 1990)
                    VerifyNaturalRivalSharedRelease(market, ContactType, SharedContacts, "CONTACTS firstRivalSharedContacts");
                if (reportingScenario && year >= 1990)
                    VerifyNaturalRivalSharedRelease(market, ReportingType, SharedReporting, "REPORTING firstRivalSharedReporting");
                if (logisticsScenario && year >= 1990)
                    VerifyNaturalRivalSharedRelease(market, LogisticsType, SharedDispatch, "LOGISTICS firstRivalSharedDispatch");
                if (versionControlScenario && year >= 1990) VerifyNaturalRivalIde(market);
                if (buildAutomationScenario && year >= 1990)
                {
                    VerifyNaturalRivalTeamBuild(market);
                    VerifyNaturalRivalIde(market);
                }
                if (softwareTestingScenario && year >= 1990)
                {
                    VerifyNaturalRivalTeamTest(market);
                    VerifyNaturalRivalIde(market);
                }
                Debug.Log(Prefix + "RELOAD PASS year=" + year);
                yield break;
            }

            // The stock SCM hardware registers its writable component on the next Unity frame.
            if (versionControlScenario && year < 1990) yield return null;
            var testSave = SaveGame.CreateSave(saveName, GameReader.NewLoadMode.Full, readOnly: false);
            Require(testSave.SaveNow(false, false, false, GameReader.NewLoadMode.Full), "the test company accepted the save request");
            float saveDeadline = Time.realtimeSinceStartup + 15f;
            while (!SaveReady(savePath))
            {
                Require(Time.realtimeSinceStartup < saveDeadline, "the test save finished writing");
                yield return null;
            }
            Debug.Log(Prefix + "SAVE PASS year=" + year);
        }

        private static void VerifyDevelopmentTools(MarketSimulation market, bool reload, bool lifecycle)
        {
            SoftwareType languages = market.SoftwareTypes[LanguageType];
            SoftwareType ide = market.SoftwareTypes[IdeType];
            Require(languages.IsUnlocked(80) && ide.IsUnlocked(80) && ide.Categories.Count == 1,
                "languages and the single IDE market are available in 1980");
            Require(languages.Categories.Count == 2 && languages.InHouse && ide.InHouse,
                "the two language categories and the IDE support in-house development");

            DesignDocumentWindow design = HUD.Instance.docWindow;
            foreach (string category in new[] { "Systems", "Application" })
            {
                design.ShowWith(LanguageType, category);
                Require(design.GetCategory().Name == category && languages.GetNeeds(category).Length == 0,
                    "the native design window opened an independent " + category + " language project");
                var features = design.FeatureCards.Single().SubFeatures.Keys.Select(feature => feature.Name).ToArray();
                string ownFeature = category == "Systems" ? "Hardware interfaces" : "Data and text libraries";
                string otherFeature = category == "Systems" ? "Data and text libraries" : "Hardware interfaces";
                Require(features.Length == 7 && features.Contains(ownFeature) && !features.Contains(otherFeature),
                    category + " shows seven selectable features with its own tools");

                var suppliers = market.GetAllProducts(archived: false)
                    .Where(product => product.Type == languages && product.Category.Name == category &&
                        !product.InHouse && !product.DevCompany.Player && product.TechLevels.ContainsKey("System"))
                    .ToArray();
                Require(suppliers.Length > 0, "a rival has released a licensable " + category + " language");
                Debug.Log(Prefix + "LANGUAGE " + category + " options=" + features.Length + " suppliers=" + suppliers.Length);
                if (lifecycle && !reload)
                    QueueLanguageDesign(design, category == "Systems");
                else
                    design.Window.Close();
            }

            if (!reload)
            {
                QueueIdeDesign(design, BasicIdeProject, integrated: false, lifecycle);
                QueueIdeDesign(design, IntegratedIdeProject, integrated: true, lifecycle);
            }

            if (lifecycle && reload)
            {
                VerifyReleasedProducts();
                return;
            }
            var projects = GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>();
            DesignDocument basic = projects.Single(project => project.SoftwareName == BasicIdeProject);
            DesignDocument integrated = projects.Single(project => project.SoftwareName == IntegratedIdeProject);
            Require(basic.Type == ide && !basic.Needs.ContainsKey(LanguageType) &&
                !basic.GetFeatures().Any(feature => feature.Name == CompilerFeature),
                "the basic IDE is a real project without a language license");
            Require(integrated.Type == ide && integrated.Needs.ContainsKey(LanguageType) &&
                integrated.GetFeatures().Any(feature => feature.Name == "Breakpoints"),
                "the integrated IDE project retained its language and selected debugger feature");
            if (lifecycle)
            {
                DevelopAndSell(market, projects, LifecycleProjects);
                VerifyReleasedProducts();
            }
            else
                Debug.Log(Prefix + "TOOL IDE languageId=" + integrated.Needs[LanguageType].ID +
                    " category=" + integrated.Needs[LanguageType].Category.Name);
        }

        private static void QueueLanguageDesign(DesignDocumentWindow design, bool systems)
        {
            var features = systems
                ? new[] { "Optimizing compiler", "Hardware interfaces", "Modular compilation" }
                : new[] { "Strong type checking", "Structured error handling", "Data and text libraries" };
            foreach (string feature in features) SelectFeature(design, feature);
            design.ProductName.text = systems ? SystemsProject : ApplicationProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }

        private static void QueueIdeDesign(DesignDocumentWindow design, string name, bool integrated, bool lifecycle)
        {
            design.ShowWith(IdeType, "Default");
            Require(design.SelectedType.Name == IdeType && design.GetOSs().Any(os => os.Category.Name == "Computer"),
                "the native IDE design selects a compatible computer OS");
            Require(design.FeatureCards.Where(card => card.Feature.Name != RepositoryIntegration).Sum(card => card.SubFeatures.Count) == 8,
                "the IDE retains its eight editor and compiler choices");
            FeatureCard compiler = design.FeatureCards.Single(card => card.Feature.Name == CompilerFeature);
            Require(compiler.MainToggle.interactable, "compiler integration is optional and available");
            compiler.MainToggle.isOn = integrated;
            if (integrated)
            {
                SelectFeature(design, "Breakpoints");
                if (lifecycle)
                {
                    SelectFeature(design, "Variable inspection");
                    SelectFeature(design, "Performance profiling");
                }
                SoftwareProduct language = design.GetNeeds()[LanguageType];
                Require(language != null && compiler.Tech.Year <= language.TechLevels[compiler.Feature.Spec].Year,
                    "the chosen language limits the compiler integration technology");
            }
            else
            {
                Require(!design.GetNeeds().ContainsKey(LanguageType), "turning compiler integration off clears the language slot");
                if (lifecycle)
                {
                    SelectFeature(design, "Syntax highlighting");
                    SelectFeature(design, "Project-wide search");
                    SelectFeature(design, "Repeatable build commands");
                }
            }
            design.ProductName.text = name;
            if (lifecycle) design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }

        private static void SelectExactPilotPlatform(DesignDocumentWindow design, string name, SoftwareProduct platform)
        {
            design.OSList.Selected.Clear();
            for (int index = 0; index < design.OSList.Items.Count; index++) design.OSList.Selected.Add(index);
            design.RemoveOS();
            design.AddOS();
            var picker = HUD.Instance.GetProductWindow("DesignDoc");
            Require(picker.ProductList.ActualItems.Contains(platform), name + " can target " + platform.Name);
            picker.ProductList.Select(platform, keepInView: false);
            picker.PressOK();
            Require(design.GetOSs().SequenceEqual(new[] { platform }), name + " targets the exact selected Computer OS");
        }

        private static void SelectFeature(DesignDocumentWindow design, string name)
        {
            var toggle = design.FeatureCards.SelectMany(card => card.SubFeatures)
                .Single(feature => feature.Key.Name == name).Value;
            Require(toggle.interactable, name + " is selectable for this design");
            toggle.isOn = true;
        }

        private static void SelectOnlyFeatures(DesignDocumentWindow design, string[] choices)
        {
            string category = design.GetCategory().Name;
            foreach (FeatureCard card in design.FeatureCards)
            {
                card.MainToggle.isOn = card.Feature.IsForced(category) ||
                    card.SubFeatures.Keys.Any(feature => choices.Contains(feature.Name));
                foreach (var toggle in card.SubFeatures.Where(feature => !choices.Contains(feature.Key.Name)))
                    toggle.Value.isOn = false;
            }
            foreach (string choice in choices) SelectFeature(design, choice);
        }

        private static void DevelopAndSell(MarketSimulation market, IEnumerable<DesignDocument> projects, string[] names,
            uint physicalCopies = 20000, ContractWork contract = null, InteractionPoint workstation = null)
        {
            var designs = names.Select(name => projects.Single(project => project.SoftwareName == name)).ToArray();
            DevelopPilotProjects(designs, contract, workstation);
            SellPilotReleases(market, names, physicalCopies);
        }

        private static void DevelopPilotProjects(DesignDocument[] designs, ContractWork contract = null, InteractionPoint workstation = null)
        {
            var specializations = designs.SelectMany(project => project.GetFeatures())
                .Concat(contract?.Features ?? Array.Empty<FeatureBase>())
                .GroupBy(feature => feature.Spec)
                .ToDictionary(group => group.Key, group => Math.Max(2, group.Max(feature => feature.Level)));
            Actor founder = GameSettings.Instance.sActorManager.Actors.First(actor => actor.employee.Founder);
            founder.employee.SetRoles(Employee.RoleBit.Designer | Employee.RoleBit.Programmer | Employee.RoleBit.Artist,
                Employee.RoleBit.None);
            foreach (var role in new[] { Employee.EmployeeRole.Designer, Employee.EmployeeRole.Programmer, Employee.EmployeeRole.Artist })
            {
                founder.employee.ChangeSkillDirect(role, 0.8f);
                foreach (var specialization in specializations)
                {
                    int additional = specialization.Value - founder.employee.GetSpecialization(role, specialization.Key);
                    founder.employee.AddSpecialization(role, specialization.Key, subtractExp: false, force: true, amount: additional);
                }
            }

            founder.UsingPoint = workstation ?? BuildTestWorkstation(out _);
            try
            {
                // Submit accelerated work to the normal project methods while the in-game date is held at launch.
                if (contract != null) CompleteProject(AcceptPilotContract(contract, founder), founder, contract);
                foreach (DesignDocument design in designs)
                    CompleteProject(design, founder);
            }
            finally
            {
                GameSettings.GameSpeed = 0;
                founder.UsingPoint = null;
            }
        }

        private static void SellPilotReleases(MarketSimulation market, string[] names, uint physicalCopies)
        {
            Company company = GameSettings.Instance.MyCompany;
            var released = names.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            foreach (SoftwareProduct product in released)
            {
                Require(product.Price > 0 && product.UnitSum == 0, "the scenario starts with an unsold paid release: " + product.Name);
                product.PhysicalCopies = physicalCopies;
                product.SetAwareness(0.2f, fromNetwork: false);
            }

            SDateTime date = SDateTime.Now();
            for (int month = 0; month < 6; month++)
            {
                date += new SDateTime(0, 1, 0);
                SimulateMarketMonth(market, date);
            }
        }

        private static void SimulateMarketMonth(MarketSimulation market, SDateTime date)
        {
            TimeOfDay.Instance.UpdateTime(date);
            market.SimulateMonth(date, presim: false);
            market.EndDay(date, GameSettings.Instance.MyCompany);
        }

        private static InteractionPoint BuildTestWorkstation(out Room room)
        {
            var settings = GameSettings.Instance;
            var plot = settings.PlayerPlots.First();
            var center = new Vector2(Mathf.Round(plot.Center.x), Mathf.Round(plot.Center.z));
            var walls = new[] { new Vector2(-3, -3), new Vector2(3, -3), new Vector2(3, 3), new Vector2(-3, 3) }
                .Select(offset => new WallEdge(center + offset, 0));
            var edges = walls.ToArray();
            settings.sRoomManager.AllSegments.AddRange(edges);
            room = BuildController.Instance.MakeRoom(edges, 0, null, clone: false, dust: false);
            settings.sRoomManager.AddRoom(room);
            Furniture desk = PlaceFurniture(room, ObjectDatabase.Instance.GetFurniture("Desk"),
                new Vector3(center.x, 0, center.y), null);
            Furniture chair = ObjectDatabase.Instance.GetAllFurnitureComponents().First(item =>
                item.Type == "Chair" && item.IsPurchasable() && item.IsUnlocked() && item.DoesSnapTo("AtTable"));
            PlaceFurniture(room, chair.gameObject, Vector3.zero, desk.SnapPoints.First(point => point.Name == "AtTable"));
            Furniture pc = PlaceFurniture(room, ObjectDatabase.Instance.GetFurniture("Old Computer"),
                Vector3.zero, desk.SnapPoints.First(point => point.Name == "OnTable"));
            return pc.InteractionPoints.First(point => point.MainAction);
        }

        private static Furniture PlaceFurniture(Room room, GameObject prefab, Vector3 position, SnapPoint snap)
        {
            Require(prefab != null, "the test workstation part is in the furniture catalog");
            Quaternion rotation = Quaternion.identity;
            if (snap != null)
            {
                position = snap.FixPosition(prefab.GetComponent<Furniture>());
                rotation = snap.transform.rotation;
            }
            bool inventory;
            Furniture placed = FurnitureBuilder.MakeFurn(position, rotation, room, null, null, 0f, false, snap,
                prefab, 0f, true, out inventory);
            Require(placed != null, "the test workstation part was placed: " + prefab.name);
            return placed;
        }

        private static void CompleteProject(DesignDocument design, Actor founder, ContractWork contract = null)
        {
            const int developmentStepLimit = 8000;
            design.SetLeadDesigner(founder.employee);
            Require(design.GetLeadDesigner() == founder.employee, "the founder can lead " + design.SoftwareName);
            ResumeWorkClock();
            int designSteps = 0;
            while (!design.HasFinished && designSteps++ < developmentStepLimit)
                design.DoWork(founder, 1f, 30f, secondary: false);
            Require(design.HasFinished, "design completed for " + design.SoftwareName +
                " (progress=" + design.RawProgress() + ", speed=" + GameSettings.GameSpeed +
                ", workstation=" + founder.GetPCAddonBonus(Employee.EmployeeRole.Designer) + ")");

            var alpha = design.PromoteAction() as SoftwareAlpha;
            Require(alpha != null, "the project entered alpha: " + design.SoftwareName);
            if (design.Server2 == PilotScmServer) VerifyStockScmRegistration(alpha);
            ResumeWorkClock();
            int alphaSteps = 0;
            while (!alpha.HasFinished && alphaSteps++ < developmentStepLimit)
                alpha.DoWork(founder, 1f, 30f, secondary: false);
            Require(alpha.HasFinished, "alpha completed for " + design.SoftwareName +
                " (progress=" + alpha.GetCodeArtProgress() + ", speed=" + GameSettings.GameSpeed +
                ", workstation=" + founder.GetPCAddonBonus(Employee.EmployeeRole.Programmer) + ")");
            const string betaConfirmation = "Promote from alpha";
            bool skipConfirmation = Options.IgnoreQuestions.Add(betaConfirmation);
            try { alpha.PromoteAction(); }
            finally { if (skipConfirmation) Options.IgnoreQuestions.Remove(betaConfirmation); }
            Require(alpha.InBeta, "the project entered beta: " + design.SoftwareName);
            ResumeWorkClock();
            for (int step = 0; step < 2000 && alpha.Bugs - alpha.FixedBugs >= 1f; step++)
            {
                float before = alpha.FixedBugs;
                alpha.DoWork(founder, 1f, 30f, secondary: false);
                if (alpha.FixedBugs <= before) break;
            }
            Company company = GameSettings.Instance.MyCompany;
            double balance = company.Money;
            alpha.PromoteAction();
            if (contract != null)
            {
                var result = HUD.Instance.contractWindow.ContractResults.Items.OfType<ContractResult>()
                    .Single(item => item.Contract == contract);
                Require(Math.Abs(company.Money - balance - result.Result) < 0.01, "native contract settlement was posted to the company's balance");
                return;
            }
            SoftwareProduct released = company.Products.Single(product => product.Name == design.SoftwareName);
            Debug.Log(Prefix + string.Format(System.Globalization.CultureInfo.InvariantCulture,
                "RELEASE {0} designSteps={1} alphaSteps={2} quality={3:F3} bugs={4} price={5:F2}",
                released.Name, designSteps, alphaSteps, released.RealQuality, released.Bugss, released.Price));
        }

        private static void ResumeWorkClock()
        {
            GameSettings.ResetForcePause();
            GameSettings.GameSpeed = 1;
            Require(GameSettings.GameSpeed > 0, "the work clock can run");
        }

        private static void VerifyReleasedProducts()
        {
            var products = GameSettings.Instance.MyCompany.Products;
            LogPaidSales(LifecycleProjects);
            SoftwareProduct basic = products.Single(release => release.Name == BasicIdeProject);
            SoftwareProduct integrated = products.Single(release => release.Name == IntegratedIdeProject);
            Require(!basic.GetTools().Any(tool => tool.Item1.Type.Name == LanguageType), "the released editor has no language license");
            SoftwareProduct language = integrated.GetTools().Single(tool => tool.Item1.Type.Name == LanguageType).Item1;
            Require(integrated.Features.Any(feature => feature.Name == "Performance profiling"), "the integrated IDE shipped its profiling feature");
            Debug.Log(Prefix + "TOOL IDE languageId=" + language.ID + " category=" + language.Category.Name);
        }

        private static void LogPaidSales(string[] names)
        {
            var products = GameSettings.Instance.MyCompany.Products;
            foreach (string name in names)
            {
                SoftwareProduct product = products.Single(release => release.Name == name);
                Require(product.UnitSum > 0, "the paid release reached customers: " + name);
                Debug.Log(Prefix + string.Format(System.Globalization.CultureInfo.InvariantCulture,
                    "SALES {0} units={1} active={2} stock={3}", name, product.UnitSum, product.Userbase, product.PhysicalCopies));
            }
        }

        private static void VerifyEditorDependency(SoftwareType type, MarketSimulation market)
        {
            SoftwareCategory category = type.Categories["Default"];
            SpecFeature feature = type.Features.Values.OfType<SpecFeature>()
                .Single(group => group.Dependencies.Contains(EditorType));
            Require(type.GetNeeds(new FeatureBase[] { feature }, category.Name).Contains(EditorType),
                type.Name + " exposes the editor dependency on its selected feature group");

            Dictionary<string, SoftwareProduct> needs = DesignDocumentWindow.GenerateNeeds(type, category);
            SoftwareProduct tool;
            Require(needs.TryGetValue(EditorType, out tool) && tool != null &&
                tool.Type.Name == EditorType && tool.ID != 0,
                "the native selector found a released editor for " + type.Name);
            TechLevel editorTech;
            Require(tool.TechLevels.TryGetValue(feature.Spec, out editorTech), "the editor supplies " + feature.Spec);

            TechLevel available = market.GetLatestTech(feature.Spec, SDateTime.Now(), category, GameSettings.Instance.MyCompany);
            string limitingTool = null;
            TechLevel capped = category.GetTechLimit(feature, needs, null, ref limitingTool, available);
            Require(capped != null && available != null && capped.Year == Math.Min(available.Year, editorTech.Year),
                "the native tech ceiling honors the editor selected for " + type.Name);
            Debug.Log(Prefix + "TOOL " + type.Name + " editorId=" + tool.ID + " tech=" + capped.ActualYear);
        }

        private static bool SaveReady(string path)
        {
            if (!File.Exists(path)) return false;
            try
            {
                using (FileStream file = File.Open(path, FileMode.Open, FileAccess.Read, FileShare.None))
                    return file.Length > 0;
            }
            catch (IOException)
            {
                return false;
            }
        }

        private static string RequiredArgument(string[] args, string name)
        {
            int index = Array.IndexOf(args, name);
            Require(index >= 0 && index + 1 < args.Length, "missing argument " + name);
            return args[index + 1];
        }

        private static void Require(bool condition, string check)
        {
            if (!condition) throw new InvalidOperationException(check);
        }
    }
}
