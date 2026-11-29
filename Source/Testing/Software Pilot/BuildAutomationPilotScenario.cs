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
                VerifyRivalRequiredTool(market, teamCategory, queue, LocalRevisionCategory, IsTeamRepository, "BUILD AUTOMATION");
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
                    QueueRequiredNetworkDesign(teamCategory, queue, TeamBuildProject, TeamBuildFeatures, LocalRevisionCategory,
                        IsTeamRepository, "BUILD AUTOMATION");
                    QueueDualLicenseIde();
                }
                else
                {
                    QueueLicenseFreeDesign(localCategory, LocalBuildProject, LocalBuildFeatures);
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
                var repository = RequireNetworkToolLicense(runner, queue, IsTeamRepository);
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

        private static void QueueLicenseFreeDesign(SoftwareCategory category, string name, string[] options)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(category.Parent.Name, category.Name);
            SelectPilotComputerOS(design, needsNetwork: false);
            Require(design.GetCategory() == category && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                category.Name + " offers seven options");
            SelectOnlyFeatures(design, options);
            Require(design.GetNeeds().Count == 0, "the local design needs no tool licenses");
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }

        private static bool QueueRequiredNetworkDesign(SoftwareCategory category, SpecFeature group, string name, string[] options,
            string incompatibleCategory, Func<SoftwareProduct, bool> compatibleTool, string logLabel)
        {
            string toolType = group.Dependencies.Single();
            var design = HUD.Instance.docWindow;
            design.ShowWith(category.Parent.Name, category.Name);
            SelectPilotComputerOS(design, needsNetwork: true);
            Require(design.GetCategory() == category && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                category.Name + " offers seven options");
            design.ProductName.text = name;
            var queue = design.FeatureCards.Single(card => card.Feature == group);
            var local = ChoosePublicTool(design, toolType, product => product.Category.Name == incompatibleCategory);
            Require(!queue.MainToggle.isOn && !queue.MainToggle.interactable &&
                design.NeedsList.Single(item => item.Value.Key == toolType).Key.gameObject.activeSelf,
                "a local tool cannot activate " + group.Name + " and the license picker remains available");
            design.DevelopClick(false);
            Require(!GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>().Any(item => item.SoftwareName == name),
                "the native develop button rejects the team design with only a local tool");
            var blocker = WindowManager.Instance.GetFrontMostWindow();
            Require(blocker != null && blocker != design.Window, "the invalid license shows a validation dialog");
            blocker.Close();

            var supplier = ChoosePublicTool(design, toolType, compatibleTool);
            Require(supplier != null && queue.MainToggle.isOn, "selecting the compatible tool restores " + group.Name + " on the same design");
            SelectOnlyFeatures(design, options);
            var needs = design.GetNeeds();
            Require(needs.Count == 1 && needs[toolType] == supplier &&
                queue.Tech.Year <= supplier.TechLevels["Network"].Year, "the team product uses its sole tool license and Network technology cap");
            RequireValidDesign(design);
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
            Debug.Log(Prefix + logLabel + " player teamAccepted=true localRejected=true localListed=" + (local != null) + " sameDesignRecovered=true");
            return local != null;
        }

        private static void RequireValidDesign(DesignDocumentWindow design)
        {
            var checkValid = typeof(DesignDocumentWindow).GetMethod("CheckValid", BindingFlags.Instance | BindingFlags.NonPublic);
            Require(checkValid != null && (bool)checkValid.Invoke(design, null), "the game validates the " + design.GetCategory().Name + " design");
        }

        private static void VerifyRivalRequiredTool(MarketSimulation market, SoftwareCategory category, SpecFeature queue,
            string incompatibleCategory, Func<SoftwareProduct, bool> compatibleTool, string logLabel)
        {
            var type = category.Parent;
            string toolType = queue.Dependencies.Single();
            var rival = market.Companies.Values.First(company => !company.Bankrupt &&
                company.Categories.Any(item => item.Key == type.Name && item.Value == category.Name));
            var date = SDateTime.Now();
            var needs = rival.ChooseNeeds(type, category.Name, date);
            Require(needs.Count == 1 && needs.TryGetValue(toolType, out var supplier) && compatibleTool(supplier),
                "the rival tool selector chooses the compatible team tool for " + category.Name);
            var local = market.GetAllProducts(archived: true).FirstOrDefault(product => product.Type.Name == toolType &&
                product.Category.Name == incompatibleCategory && !product.InHouse && !product.TechLevels.ContainsKey("Network"));
            Require(local != null, "the rival rejection check has a released " + incompatibleCategory + " for comparison");
            var platforms = rival.ChooseOS(type, date);
            Require(platforms != null && platforms.Length > 0 && type.GetValidSpecs(platforms).Contains("Network"),
                "the rival " + category.Name + " can target Network-capable operating systems");
            var validSpecs = type.GetValidSpecs(platforms);
            var localNeeds = new Dictionary<string, SoftwareProduct> { [toolType] = local };
            var teamTech = SimulatedCompany.PickTechs(category, date, needs, null, rival);
            var localTech = SimulatedCompany.PickTechs(category, date, localNeeds, null, rival);
            var target = new[] { 0.2, 0.3, 0.5 };
            var withTeam = type.GenerateFeatures(1f, category, needs, teamTech, validSpecs, date, target, new System.Random(24));
            Require(withTeam != null && withTeam.Contains(queue), "rival feature generation accepts the team tool and activates " + queue.Name);
            Require(localTech == null || type.GenerateFeatures(1f, category, localNeeds, localTech, validSpecs, date, target, new System.Random(24)) == null,
                "native rival design logic cannot generate " + category.Name + " from a local tool");
            Debug.Log(Prefix + logLabel + " rivals teamAccepted=true localRejected=true");
        }

        private static void VerifyNaturalRivalTeamBuild(MarketSimulation market)
        {
            var type = market.SoftwareTypes[BuildAutomationType];
            VerifyNaturalRivalRequiredToolRelease(market, type.Categories[TeamBuildCategory], (SpecFeature)type.Features[BuildQueue],
                IsTeamRepository, "BUILD AUTOMATION firstRivalTeamBuildServer");
        }

        private static void VerifyNaturalRivalRequiredToolRelease(MarketSimulation market, SoftwareCategory category, SpecFeature queue,
            Func<SoftwareProduct, bool> compatibleTool, string logKey)
        {
            var date = SDateTime.Now();
            for (int month = 0; month <= 48; month++)
            {
                var releases = market.GetAllProducts(archived: true).Where(product =>
                    product.Type == category.Parent && product.Category == category && !product.DevCompany.Player)
                    .OrderBy(product => product.Release.ToInt()).ToArray();
                if (releases.Length > 0)
                {
                    foreach (var product in releases) RequireNetworkToolLicense(product, queue, compatibleTool);
                    var first = releases[0];
                    Debug.Log(Prefix + logKey + "=" + first.Release.ToCompactString() +
                        " supplierId=" + RequireNetworkToolLicense(first, queue, compatibleTool).ID);
                    return;
                }
                if (month < 48)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }
            Require(false, "a rival ships " + category.Name + " with its tool license within four simulated years of reload");
        }

        private static SoftwareProduct RequireNetworkToolLicense(SoftwareProduct product, SpecFeature queue, Func<SoftwareProduct, bool> compatibleTool)
        {
            var tools = product.GetTools().Select(tool => tool.Item1).ToArray();
            Require(tools.Length == 1 && compatibleTool(tools[0]) && product.Features.Contains(queue) &&
                product.TechLevels["Network"].Year <= tools[0].TechLevels["Network"].Year,
                product.Name + " shipped with " + queue.Name + " and the required team license");
            return tools[0];
        }
    }
}
