using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string BuildAutomationType = "Build Automation";
        private const string LocalBuildCategory = "Local Build Runner";
        private const string TeamBuildCategory = "Team Build Server";
        private const string BuildQueue = "Build queue";
        private const string LocalBuildProject = "Pilot Local Build Runner";
        private const string TeamBuildProject = "Pilot Team Build Server";
        private static readonly string[] LocalBuildFeatures = { "Dependency ordering", "Build targets", "Clean rebuilds" };
        private static readonly string[] TeamBuildFeatures = { "Build logs", "Revision-triggered builds", "Parallel workers" };

        private static void VerifyBuildAutomation(MarketSimulation market, bool reload)
        {
            var type = market.SoftwareTypes[BuildAutomationType];
            var localCategory = type.Categories[LocalBuildCategory];
            var teamCategory = type.Categories[TeamBuildCategory];
            var queue = (SpecFeature)type.Features[BuildQueue];
            Require(type.InHouse && type.Categories.Count == 2 && localCategory.IsUnlocked(80) &&
                !teamCategory.IsUnlocked(89) && teamCategory.IsUnlocked(90), "local and team build tools support in-house development and open in their designated years");
            Require(queue.Spec == "Network" && queue.IsForced(TeamBuildCategory) && !queue.IsCompatible(LocalBuildCategory) &&
                queue.Dependencies.SequenceEqual(new[] { VersionControlType }) && type.GetNeeds(LocalBuildCategory).Length == 0,
                "only Team Build Server requires a Team Repository");

            bool teamEra = SDateTime.Now().RealYear >= 1990;
            var localRivals = market.GetAllProducts(archived: teamEra).Where(product => product.Type == type &&
                product.Category == localCategory && !product.DevCompany.Player).ToArray();
            Require((teamEra || localRivals.Length > 0) &&
                localRivals.All(product => !product.GetTools().Any() && !product.TechLevels.ContainsKey("Network")),
                "rivals ship local build runners without tool licenses or Network");
            string[] projects = teamEra ? new[] { TeamBuildProject, DualLicenseIdeProject } : new[] { LocalBuildProject };

            if (teamEra)
            {
                if (!reload) AdvanceToTeamRepositorySupply(market);
                VerifyRivalTeamBuild(market, type, teamCategory, queue);
            }
            else
            {
                Require(market.GetAllProducts(archived: false).All(product => product.Category != teamCategory), "no team build servers ship in 1980");
                Debug.Log(Prefix + "BUILD AUTOMATION localRivals=" + localRivals.Length + " teamBuildServerLocked=true");
            }

            if (!reload)
            {
                if (teamEra)
                {
                    QueueTeamBuild();
                    QueueDualLicenseIde();
                }
                else
                {
                    QueueLocalBuild();
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects, physicalCopies: 100000);
            }

            var products = GameSettings.Instance.MyCompany.Products;
            var runner = products.Single(product => product.Name == projects[0]);
            string[] options = teamEra ? TeamBuildFeatures : LocalBuildFeatures;
            Require(runner.Type == type && runner.Category == (teamEra ? teamCategory : localCategory) &&
                options.All(name => runner.Features.Any(feature => feature.Name == name)), "the build tool retained its category and selected features");
            if (teamEra)
            {
                var repository = RequireBuildRepositoryLicense(runner);
                Require(!repository.DevCompany.Player, "the player uses a rival Team Repository");
                Debug.Log(Prefix + "TOOL Team Build Server repositoryId=" + repository.ID + " tech=" + repository.TechLevels["Network"].ActualYear);

                var ide = products.Single(product => product.Name == DualLicenseIdeProject);
                var licenses = RequireDualIdeLicenses(ide);
                Require(DualIdeFeatures.All(name => ide.Features.Any(feature => feature.Name == name)),
                    "the IDE still carries its compiler and repository features");
                Debug.Log(Prefix + "TOOL IDE compilerId=" + licenses.Item1.ID + " teamRepositoryId=" + licenses.Item2.ID);
            }
            else
            {
                Require(!runner.GetTools().Any() && !runner.Features.Contains(queue) && !runner.TechLevels.ContainsKey("Network"),
                    "the local runner shipped without a tool license or Network");
            }
            LogPaidSales(projects);
        }

        private static void QueueLocalBuild()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(BuildAutomationType, LocalBuildCategory);
            SelectPilotComputerOS(design, needsNetwork: false);
            Require(design.GetCategory().Name == LocalBuildCategory && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                "Local Build Runner offers seven options");
            SelectOnlyFeatures(design, LocalBuildFeatures);
            Require(design.GetNeeds().Count == 0, "the local design needs no tool licenses");
            design.ProductName.text = LocalBuildProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }

        private static void QueueTeamBuild()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(BuildAutomationType, TeamBuildCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            Require(design.GetCategory().Name == TeamBuildCategory && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                "Team Build Server offers seven options");
            design.ProductName.text = TeamBuildProject;
            var queue = design.FeatureCards.Single(card => card.Feature.Name == BuildQueue);
            var local = ChoosePublicTool(design, VersionControlType, product => product.Category.Name == LocalRevisionCategory);
            Require(!queue.MainToggle.isOn && !queue.MainToggle.interactable &&
                design.NeedsList.Single(item => item.Value.Key == VersionControlType).Key.gameObject.activeSelf,
                "a local tool cannot activate the required build queue and the license picker remains available");
            design.DevelopClick(false);
            Require(!GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>().Any(item => item.SoftwareName == TeamBuildProject),
                "the native develop button rejects a team build with only a local revision control tool");
            var blocker = WindowManager.Instance.GetFrontMostWindow();
            Require(blocker != null && blocker != design.Window, "the invalid license shows a validation dialog");
            blocker.Close();

            var repository = ChoosePublicTool(design, VersionControlType, IsTeamRepository);
            Require(repository != null && queue.MainToggle.isOn, "selecting a Team Repository restores the required build queue on the same design");
            SelectOnlyFeatures(design, TeamBuildFeatures);
            var needs = design.GetNeeds();
            Require(needs.Count == 1 && needs[VersionControlType] == repository &&
                queue.Tech.Year <= repository.TechLevels["Network"].Year, "the team product uses only its compatible repository license and is capped by its Network technology");
            var checkValid = typeof(DesignDocumentWindow).GetMethod("CheckValid", BindingFlags.Instance | BindingFlags.NonPublic);
            Require(checkValid != null && (bool)checkValid.Invoke(design, null), "the game validates the corrected Team Build Server design");
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
            Debug.Log(Prefix + "BUILD AUTOMATION player teamAccepted=true localRejected=true localListed=" + (local != null) + " sameDesignRecovered=true");
        }

        private static void VerifyRivalTeamBuild(MarketSimulation market, SoftwareType type, SoftwareCategory category, SpecFeature queue)
        {
            var rival = market.Companies.Values.First(company => !company.Bankrupt &&
                company.Categories.Any(item => item.Key == BuildAutomationType && item.Value == TeamBuildCategory));
            var date = SDateTime.Now();
            var needs = rival.ChooseNeeds(type, TeamBuildCategory, date);
            Require(needs.Count == 1 && needs.TryGetValue(VersionControlType, out var repository) && IsTeamRepository(repository),
                "the rival tool selector chooses a Team Repository for the team build server");
            var local = market.GetAllProducts(archived: false).First(product => product.Type.Name == VersionControlType &&
                product.Category.Name == LocalRevisionCategory && !product.InHouse && !product.TechLevels.ContainsKey("Network"));
            var platforms = rival.ChooseOS(type, date);
            Require(platforms != null && platforms.Length > 0 && type.GetValidSpecs(platforms).Contains("Network"),
                "rival team build servers can target Network-capable operating systems");
            var validSpecs = type.GetValidSpecs(platforms);
            var localNeeds = new Dictionary<string, SoftwareProduct> { [VersionControlType] = local };
            var teamTech = SimulatedCompany.PickTechs(category, date, needs, null, rival);
            var localTech = SimulatedCompany.PickTechs(category, date, localNeeds, null, rival);
            var target = new[] { 0.2, 0.3, 0.5 };
            var withTeam = type.GenerateFeatures(1f, category, needs, teamTech, validSpecs, date, target, new System.Random(24));
            Require(withTeam != null && withTeam.Contains(queue), "rival feature generation accepts the team build with its required queue");
            Require(localTech == null || type.GenerateFeatures(1f, category, localNeeds, localTech, validSpecs, date, target, new System.Random(24)) == null,
                "native rival design logic cannot generate a Team Build Server from a local revision control tool");
            Debug.Log(Prefix + "BUILD AUTOMATION rivals teamAccepted=true localRejected=true");
        }

        private static void VerifyNaturalRivalTeamBuild(MarketSimulation market)
        {
            var type = market.SoftwareTypes[BuildAutomationType];
            var category = type.Categories[TeamBuildCategory];
            var date = SDateTime.Now();
            for (int month = 0; month <= 48; month++)
            {
                var releases = market.GetAllProducts(archived: true).Where(product =>
                    product.Type == type && product.Category == category && !product.DevCompany.Player)
                    .OrderBy(product => product.Release.ToInt()).ToArray();
                if (releases.Length > 0)
                {
                    foreach (var product in releases) RequireBuildRepositoryLicense(product);
                    var first = releases[0];
                    Debug.Log(Prefix + "BUILD AUTOMATION firstRivalTeamBuildServer=" + first.Release.ToCompactString() +
                        " repositoryId=" + RequireBuildRepositoryLicense(first).ID);
                    return;
                }
                if (month < 48)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }
            Require(false, "a rival ships a Team Build Server with a Team Repository license within four simulated years of reload");
        }

        private static SoftwareProduct RequireBuildRepositoryLicense(SoftwareProduct product)
        {
            var tools = product.GetTools().Select(tool => tool.Item1).ToArray();
            Require(tools.Length == 1 && IsTeamRepository(tools[0]) && product.Features.Any(feature => feature.Name == BuildQueue) &&
                product.TechLevels["Network"].Year <= tools[0].TechLevels["Network"].Year,
                product.Name + " shipped with the required build queue and one Team Repository license");
            return tools[0];
        }
    }
}
