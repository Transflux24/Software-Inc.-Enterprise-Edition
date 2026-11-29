using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string VersionControlType = "Version Control Software";
        private const string LocalRevisionCategory = "Local Revision Control";
        private const string TeamRepositoryCategory = "Team Repository";
        private const string RepositoryIntegration = "Repository integration";
        private const string PilotScmServer = "Pilot stock SCM";
        private const string LocalRevisionProject = "Pilot Local Revision Control";
        private const string StockScmProject = "Pilot Stock SCM IDE";
        private const string TeamRepositoryProject = "Pilot Team Repository";
        private const string DualLicenseIdeProject = "Pilot Dual-license IDE";
        private static readonly string[] LocalRevisionFeatures = { "Revision comparison", "Folder snapshots", "Generated-file exclusions" };
        private static readonly string[] TeamRepositoryFeatures = { "Release labels", "Branch and merge", "Checkout locks" };
        private static readonly string[] DualIdeFeatures = { "Project files", "Breakpoints", "Change browser", "Merge conflict editor" };

        private static void VerifyVersionControl(MarketSimulation market, bool reload)
        {
            var type = market.SoftwareTypes[VersionControlType];
            var ide = market.SoftwareTypes[IdeType];
            var repository = (SpecFeature)ide.Features[RepositoryIntegration];
            var compiler = (SpecFeature)ide.Features[CompilerFeature];
            Require(type.Categories.Count == 2 && type.InHouse && type.Categories[LocalRevisionCategory].IsUnlocked(80) &&
                !type.Categories[TeamRepositoryCategory].IsUnlocked(89) && type.Categories[TeamRepositoryCategory].IsUnlocked(90),
                "local and team version control support in-house development and unlock in their designated eras");
            Require(ide.Categories.Count == 1 && compiler.Spec == "System" && compiler.Dependencies.SequenceEqual(new[] { LanguageType }) &&
                repository.Spec == "Network" && !repository.IsForced("Default") && !repository.IsUnlocked(89) && repository.IsUnlocked(90) &&
                repository.Dependencies.SequenceEqual(new[] { VersionControlType }),
                "the existing IDE market keeps separate optional language and repository licenses");

            var local = market.GetAllProducts(archived: false).Where(product =>
                product.Type == type && product.Category.Name == LocalRevisionCategory && !product.InHouse && !product.DevCompany.Player).ToArray();
            Require(local.Length > 0 && local.All(product => !product.TechLevels.ContainsKey("Network")),
                "the market offers local revision control without Network support");
            bool teamEra = SDateTime.Now().RealYear >= 1990;
            string[] projects = teamEra ? new[] { TeamRepositoryProject, DualLicenseIdeProject } : new[] { LocalRevisionProject, StockScmProject };
            if (teamEra)
            {
                if (!reload) AdvanceToTeamRepositorySupply(market);
                VerifyRivalIdeDesign(market, ide, compiler, repository, local[0]);
            }
            else
            {
                Require(market.GetAllProducts(archived: false).All(product => !IsTeamRepository(product)),
                    "no team repository is available in 1980");
            }

            if (!reload)
            {
                InteractionPoint workstation = null;
                if (teamEra)
                {
                    QueueVersionControl(TeamRepositoryCategory, TeamRepositoryProject, TeamRepositoryFeatures, needsNetwork: true);
                    QueueDualLicenseIde();
                }
                else
                {
                    QueueVersionControl(LocalRevisionCategory, LocalRevisionProject, LocalRevisionFeatures, needsNetwork: false);
                    workstation = InstallPilotScmServer();
                    QueueStockScmIde();
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects,
                    physicalCopies: 100000, workstation: workstation);
            }

            var products = GameSettings.Instance.MyCompany.Products;
            var tool = products.Single(product => product.Name == projects[0]);
            var editor = products.Single(product => product.Name == projects[1]);
            Require(tool.Type == type && tool.Category.Name == (teamEra ? TeamRepositoryCategory : LocalRevisionCategory) &&
                IsTeamRepository(tool) == teamEra && tool.TechLevels.ContainsKey("Network") == teamEra &&
                (teamEra ? TeamRepositoryFeatures : LocalRevisionFeatures).All(name => tool.Features.Any(feature => feature.Name == name)),
                "the released version control tool has the selected features and correct Network capability");
            Require(editor.Type == ide, "the tested editor shipped in the IDE market");
            if (teamEra)
            {
                var licenses = RequireDualIdeLicenses(editor);
                Require(DualIdeFeatures.All(name => editor.Features.Any(feature => feature.Name == name)) &&
                    !licenses.Item1.DevCompany.Player && !licenses.Item2.DevCompany.Player,
                    "the IDE kept both independent integrations and their rival licenses");
                Debug.Log(Prefix + "TOOL IDE compilerId=" + licenses.Item1.ID + " teamRepositoryId=" + licenses.Item2.ID);
            }
            else
            {
                var settings = GameSettings.Instance;
                var server = settings.GetServerGroup(PilotScmServer);
                var hosts = UnityEngine.Object.FindObjectsOfType<Server>();
                Require(server != null && server.Servers.OfType<Server>().Any(), "the stock SCM server and its hardware persist" +
                    " (groups=" + string.Join(",", settings.GetAllServerGroups().Select(group => group.Name)) +
                    "; placed hosts=" + string.Join(",", hosts.Select(host => host.ServerName + ":" + host.DID)) + ")");
                Require(GameSettings.GetPrefServer("DesignSCM", out var preferred) && preferred == server,
                    "the native IDE design preference points to the SCM server group");
                Require(!editor.GetTools().Any() && !editor.Features.Contains(repository),
                    "the SCM-only IDE release carries no tool license");
                Debug.Log(Prefix + "SCM stockServer=" + server.Name + " ideToolLicenses=0");
            }
            LogPaidSales(projects);
        }

        private static void AdvanceToTeamRepositorySupply(MarketSimulation market)
        {
            var date = SDateTime.Now();
            for (int month = 0; month <= 5; month++)
            {
                var supplier = market.GetAllProducts(archived: false).FirstOrDefault(product =>
                    IsTeamRepository(product) && !product.InHouse && !product.DevCompany.Player && product.FairPrice(date));
                if (supplier != null)
                {
                    Debug.Log(Prefix + "VERSION CONTROL firstLicensableTeamRepository=" + supplier.Release.ToCompactString());
                    return;
                }
                if (month < 5)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }
            Require(false, "a rival ships a licensable Team Repository in the first six months of 1990");
        }

        private static void QueueVersionControl(string category, string name, string[] features, bool needsNetwork)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(VersionControlType, category);
            Require(design.GetCategory().Name == category && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                category + " offers seven selectable features");
            SelectPilotComputerOS(design, needsNetwork);
            SelectOnlyFeatures(design, features);
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }

        private static InteractionPoint InstallPilotScmServer()
        {
            var workstation = BuildTestWorkstation(out var room);
            var plot = GameSettings.Instance.PlayerPlots.First();
            var available = ObjectDatabase.Instance.GetAllFurnitureComponents()
                .Where(item => item.IsPurchasable() && item.IsUnlocked()).ToArray();
            var prefab = available.First(item => item.Type == "Server" && item.GetComponent<Server>() != null);
            var position = new Vector3(Mathf.Round(plot.Center.x) + 2, 0, Mathf.Round(plot.Center.z) + 2);
            SnapPoint mount = null;
            if (prefab.IsSnapping)
            {
                var stand = available.First(item => !item.IsSnapping && !item.WallFurn &&
                    item.SnapPoints?.Any(point => prefab.DoesSnapTo(point.Name)) == true);
                mount = PlaceFurniture(room, stand.gameObject, position, null).SnapPoints
                    .First(point => prefab.DoesSnapTo(point.Name));
            }
            var server = PlaceFurniture(room, prefab.gameObject, position, mount).GetComponent<Server>();
            server.PreWired = true;
            server.ServerName = PilotScmServer;
            Require(server.Group != null && server.Group.Servers.Contains(server), "the stock server joined the SCM server group");
            return workstation;
        }

        private static void QueueStockScmIde()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(IdeType, "Default");
            SelectPilotComputerOS(design, needsNetwork: false);
            Require(design.FeatureCards.All(card => card.Feature.Name != RepositoryIntegration || !card.MainToggle.interactable),
                "IDE repository integration is locked in 1980");
            SelectOnlyFeatures(design, new[] { "Syntax highlighting", "Project-wide search", "Project files" });
            var group = GameSettings.Instance.GetServerGroup(PilotScmServer);
            design.SCMCombo.SelectedItem = group;
            Require(design.SCMCombo.GetSelected<ServerGroup>() == group && design.GetNeeds().Count == 0,
                "the native SCM picker accepts the stock server without any tool licenses");
            design.ProductName.text = StockScmProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
            var project = GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>().Single(item => item.SoftwareName == StockScmProject);
            Require(project.Server2 == PilotScmServer && project.Needs.Count == 0, "the IDE design retained its native SCM assignment");
        }

        private static void VerifyStockScmRegistration(SoftwareAlpha alpha)
        {
            var group = GameSettings.Instance.GetServerGroup(PilotScmServer);
            group.RefreshPower();
            Require(alpha.Server2 == PilotScmServer && group.Items.Contains(alpha) && group.PowerSum > 0f &&
                alpha.GetLoadRequirement() > 0f && alpha.Needs.Count == 0,
                "the stock server registers the developing IDE and its source control load independently of tool licensing");
            var updateHour = typeof(TimeOfDay).GetMethod("UpdateHour", BindingFlags.Instance | BindingFlags.NonPublic);
            var boost = typeof(SoftwareAlpha).GetField("SourceControlBoost", BindingFlags.Instance | BindingFlags.NonPublic);
            Require(updateHour != null && boost != null, "the stock hourly SCM load distributor is available");
            updateHour.Invoke(TimeOfDay.Instance, new object[] { false });
            Require(group.LastUsed > 0f && (float)boost.GetValue(alpha) > 0f, "the stock SCM server delivers the native development boost");
            Debug.Log(Prefix + "SCM alphaRegistered=true stockBoostDelivered=true");
        }

        private static void QueueDualLicenseIde()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(IdeType, "Default");
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, DualIdeFeatures);
            var compiler = design.FeatureCards.Single(card => card.Feature.Name == CompilerFeature);
            var repository = design.FeatureCards.Single(card => card.Feature.Name == RepositoryIntegration);
            var language = ChoosePublicTool(design, LanguageType, product => product.TechLevels.ContainsKey("System"));
            var team = ChoosePublicTool(design, VersionControlType, IsTeamRepository);
            var needs = design.GetNeeds();
            Require(language != null && team != null && compiler.MainToggle.isOn && repository.MainToggle.isOn &&
                needs.Count == 2 && needs[LanguageType] == language && needs[VersionControlType] == team &&
                compiler.Tech.Year <= language.TechLevels["System"].Year && repository.Tech.Year <= team.TechLevels["Network"].Year,
                "the IDE picker accepts and independently caps both licenses");
            design.ProductName.text = DualLicenseIdeProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);

            design.ShowWith(IdeType, "Default");
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, DualIdeFeatures);
            var originalLanguage = design.GetNeeds()[LanguageType];
            var local = ChoosePublicTool(design, VersionControlType, product => product.Category.Name == LocalRevisionCategory);
            if (local != null)
            {
                repository = design.FeatureCards.Single(card => card.Feature.Name == RepositoryIntegration);
                Require(!repository.MainToggle.isOn && !repository.MainToggle.interactable &&
                    !design.GetFeatures().Any(feature => feature.Spec == "Network") &&
                    !design.GetNeeds().ContainsKey(VersionControlType), "local revision control cannot satisfy IDE repository integration");
            }
            Require(design.GetNeeds()[LanguageType] == originalLanguage && design.GetFeatures().Any(feature => feature.Name == "Breakpoints"),
                "rejecting the local repository preserves compiler integration");
            design.Window.Close();
            Debug.Log(Prefix + "VERSION CONTROL player teamAccepted=true localRejected=true localListed=" + (local != null));
        }

        private static void VerifyRivalIdeDesign(MarketSimulation market, SoftwareType ide, SpecFeature compiler,
            SpecFeature repository, SoftwareProduct local)
        {
            var rival = market.Companies.Values.First(company => !company.Bankrupt && company.Categories.Any(item => item.Key == IdeType));
            var date = SDateTime.Now();
            var needs = rival.ChooseNeeds(ide, "Default", date);
            Require(needs.TryGetValue(VersionControlType, out var team) && IsTeamRepository(team) &&
                needs.TryGetValue(LanguageType, out var language) && language.TechLevels.ContainsKey("System"),
                "the native rival selector chooses a Team Repository and a separate language");
            var platforms = rival.ChooseOS(ide, date);
            if (platforms == null || platforms.Length == 0 || !ide.GetValidSpecs(platforms).Contains("Network"))
            {
                platforms = market.GetAllProducts(archived: false).FirstOrDefault(product =>
                    product.Type == ide && !product.DevCompany.Player && product.Features.Contains(repository))?.GetOSs().ToArray() ??
                    rival.Releases.FirstOrDefault(project => project.Type == ide && project.Features.Contains(repository))?.OSs;
            }
            Require(platforms != null && platforms.Length > 0 && ide.GetValidSpecs(platforms).Contains("Network"),
                "the rival can target a Network-capable platform for repository integration");
            var validSpecs = ide.GetValidSpecs(platforms);
            var category = ide.Categories["Default"];
            var localNeeds = new Dictionary<string, SoftwareProduct>(needs) { [VersionControlType] = local };
            var serverTech = SimulatedCompany.PickTechs(category, date, needs, null, rival);
            var localTech = SimulatedCompany.PickTechs(category, date, localNeeds, null, rival);
            var audience = new[] { 0.25, 0.25, 0.50 };
            var withTeam = ide.GenerateFeatures(1f, category, needs, serverTech, validSpecs, date, audience, new System.Random(24));
            var withLocal = ide.GenerateFeatures(1f, category, localNeeds, localTech, validSpecs, date, audience, new System.Random(24));
            Require(withTeam != null && withTeam.Contains(compiler) && withTeam.Contains(repository),
                "rival IDE feature generation accepts both integrations with a Team Repository");
            Require(withLocal != null && withLocal.Contains(compiler) && withLocal.All(feature => feature.Spec != "Network") &&
                !ide.GetNeeds(withLocal, "Default").Contains(VersionControlType), "a local repository drops only the rival's repository integration");
            Debug.Log(Prefix + "VERSION CONTROL rivals teamAccepted=true localRejected=true compilerRetained=true");
        }

        private static void VerifyNaturalRivalIde(MarketSimulation market)
        {
            var ide = market.SoftwareTypes[IdeType];
            var repository = ide.Features[RepositoryIntegration];
            var date = SDateTime.Now();
            for (int month = 0; month <= 48; month++)
            {
                var releases = market.GetAllProducts(archived: true).Where(product =>
                    product.Type == ide && !product.DevCompany.Player && product.Features.Contains(repository))
                    .OrderBy(product => product.Release.ToInt()).ToArray();
                foreach (var candidate in releases)
                {
                    Require(candidate.GetTools().Count(tool => IsTeamRepository(tool.Item1)) == 1 &&
                        candidate.GetTools().Count(tool => tool.Item1.Type.Name == VersionControlType) == 1,
                        candidate.Name + " licenses one Team Repository for repository integration");
                }
                var release = releases.FirstOrDefault(product => product.Features.Any(feature => feature.Name == CompilerFeature));
                if (release != null)
                {
                    var licenses = RequireDualIdeLicenses(release);
                    Debug.Log(Prefix + "VERSION CONTROL firstRivalIntegratedIDE=" + release.Release.ToCompactString() +
                        " compilerId=" + licenses.Item1.ID + " teamRepositoryId=" + licenses.Item2.ID);
                    return;
                }
                if (month < 48)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }
            Require(false, "a rival ships an IDE with both integrations within four simulated years of reload");
        }

        private static Tuple<SoftwareProduct, SoftwareProduct> RequireDualIdeLicenses(SoftwareProduct ide)
        {
            var tools = ide.GetTools().Select(tool => tool.Item1).ToArray();
            Require(tools.Length == 2 && tools.Count(tool => tool.Type.Name == LanguageType) == 1 && tools.Count(IsTeamRepository) == 1 &&
                ide.Features.Any(feature => feature.Name == CompilerFeature) && ide.Features.Any(feature => feature.Name == RepositoryIntegration),
                ide.Name + " ships both integrations with one license for each");
            var compiler = tools.Single(tool => tool.Type.Name == LanguageType);
            var repository = tools.Single(IsTeamRepository);
            Require(ide.TechLevels["System"].Year <= compiler.TechLevels["System"].Year &&
                ide.TechLevels["Network"].Year <= repository.TechLevels["Network"].Year,
                ide.Name + " retains both license technology caps");
            return Tuple.Create(compiler, repository);
        }

        private static bool IsTeamRepository(SoftwareProduct product)
        {
            return product.Type.Name == VersionControlType && product.Category.Name == TeamRepositoryCategory &&
                product.TechLevels.ContainsKey("Network");
        }
    }
}
