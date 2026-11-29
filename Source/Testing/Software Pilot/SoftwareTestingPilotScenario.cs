using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string SoftwareTestingType = "Software Testing";
        private const string LocalTestCategory = "Local Test Runner";
        private const string TeamTestCategory = "Team Test Server";
        private const string TestQueue = "Test queue";
        private const string LocalTestProject = "Pilot Local Test Runner";
        private const string TeamTestProject = "Pilot Team Test Server";
        private static readonly string[] LocalTestFeatures = { "Test fixtures", "Expected output comparisons", "Failed-test reruns" };
        private static readonly string[] TeamTestFeatures = { "Failure reports", "Run on build completion", "Parallel test jobs" };

        private static void VerifySoftwareTesting(MarketSimulation market, bool reload)
        {
            var type = market.SoftwareTypes[SoftwareTestingType];
            var local = type.Categories[LocalTestCategory];
            var team = type.Categories[TeamTestCategory];
            var queue = (SpecFeature)type.Features[TestQueue];
            Require(type.InHouse && type.Categories.Count == 2 && local.IsUnlocked(80) &&
                !team.IsUnlocked(89) && team.IsUnlocked(90), "the local and team testing categories open in their designated years and allow in-house development");
            Require(queue.Spec == "Network" && queue.IsForced(TeamTestCategory) && !queue.IsCompatible(LocalTestCategory) &&
                queue.Dependencies.SequenceEqual(new[] { BuildAutomationType }) && type.GetNeeds(LocalTestCategory).Length == 0,
                "only the team testing category requires a compatible Build Automation tool");

            bool teamEra = SDateTime.Now().RealYear >= 1990;
            string[] projects = teamEra ? new[] { TeamTestProject, DualLicenseIdeProject } : new[] { LocalTestProject };
            var localRivals = market.GetAllProducts(archived: teamEra).Where(product =>
                product.Type == type && product.Category == local && !product.DevCompany.Player).ToArray();
            Require((teamEra || localRivals.Length > 0) &&
                localRivals.All(product => !product.GetTools().Any() && !product.TechLevels.ContainsKey("Network")),
                "rival local test runners ship without licenses");
            if (teamEra)
            {
                if (!reload)
                {
                    AdvanceToTeamBuildSupply(market);
                    EnsureLocalBuildRunnerForPilot(market);
                }
                VerifyRivalRequiredTool(market, team, queue, LocalBuildCategory, IsTeamBuildServer, "SOFTWARE TESTING");
            }
            else
            {
                Require(market.GetAllProducts(archived: false).All(product => product.Category != team),
                    "no team test servers ship in 1980");
                Debug.Log(Prefix + "SOFTWARE TESTING localRivals=" + localRivals.Length + " teamTestServerLocked=true");
            }

            if (!reload)
            {
                if (teamEra)
                {
                    Require(QueueRequiredNetworkDesign(team, queue, TeamTestProject, TeamTestFeatures, LocalBuildCategory,
                        IsTeamBuildServer, "SOFTWARE TESTING"), "the player tested a listed Local Build Runner in the native picker");
                    QueueDualLicenseIde();
                }
                else
                {
                    QueueLicenseFreeDesign(local, LocalTestProject, LocalTestFeatures);
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects, physicalCopies: 100000);
            }

            var products = GameSettings.Instance.MyCompany.Products;
            var runner = products.Single(product => product.Name == projects[0]);
            string[] selectedFeatures = teamEra ? TeamTestFeatures : LocalTestFeatures;
            Require(runner.Type == type && runner.Category == (teamEra ? team : local) &&
                selectedFeatures.All(name => runner.Features.Any(feature => feature.Name == name)),
                "the testing product kept its selected category and features");
            if (teamEra)
            {
                var supplier = RequireNetworkToolLicense(runner, queue, IsTeamBuildServer);
                var buildQueue = (SpecFeature)market.SoftwareTypes[BuildAutomationType].Features[BuildQueue];
                var repository = RequireNetworkToolLicense(supplier, buildQueue, IsTeamRepository);
                Require(!supplier.DevCompany.Player, "the team test server licensed a rival team build server");
                Debug.Log(Prefix + "TOOL Team Test Server buildServerId=" + supplier.ID + " repositoryId=" + repository.ID);

                var ide = products.Single(product => product.Name == DualLicenseIdeProject);
                var licenses = RequireDualIdeLicenses(ide);
                Require(DualIdeFeatures.All(name => ide.Features.Any(feature => feature.Name == name)),
                    "the IDE kept both existing integrations and their features");
                Debug.Log(Prefix + "TOOL IDE compilerId=" + licenses.Item1.ID + " teamRepositoryId=" + licenses.Item2.ID);
            }
            else
            {
                Require(!runner.GetTools().Any() && !runner.Features.Contains(queue) && !runner.TechLevels.ContainsKey("Network"),
                    "the local test runner shipped without tool licenses or Network");
            }
            LogPaidSales(projects);
        }

        private static void AdvanceToTeamBuildSupply(MarketSimulation market)
        {
            var date = SDateTime.Now();
            for (int month = 0; month <= 12; month++)
            {
                var supplier = market.GetAllProducts(archived: false).FirstOrDefault(product =>
                    IsTeamBuildServer(product) && !product.InHouse && !product.DevCompany.Player && product.FairPrice(date));
                if (supplier != null)
                {
                    Debug.Log(Prefix + "SOFTWARE TESTING firstLicensableTeamBuildServer=" + supplier.Release.ToCompactString());
                    return;
                }
                if (month < 12)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }
            Require(false, "the 1990 market produces a licensable Team Build Server within twelve simulated months");
        }

        private static void VerifyNaturalRivalTeamTest(MarketSimulation market)
        {
            var type = market.SoftwareTypes[SoftwareTestingType];
            VerifyNaturalRivalRequiredToolRelease(market, type.Categories[TeamTestCategory], (SpecFeature)type.Features[TestQueue],
                IsTeamBuildServer, "SOFTWARE TESTING firstRivalTeamTestServer");
        }

        private static void EnsureLocalBuildRunnerForPilot(MarketSimulation market)
        {
            var type = market.SoftwareTypes[BuildAutomationType];
            var category = type.Categories[LocalBuildCategory];
            if (market.GetAllProducts(archived: false).Any(product => product.Type == type && product.Category == category &&
                !product.InHouse && !product.DevCompany.Player)) return;

            var date = SDateTime.Now();
            var developer = market.Companies.Values.FirstOrDefault(company => !company.Bankrupt &&
                company.Categories.Any(specialty => specialty.Key == type.Name && specialty.Value == category.Name));
            if (developer == null)
            {
                var companyType = market.CompanyTypes["Local Build Runner Developers"];
                developer = new SimulatedCompany("Pilot Local Build Supplier", date, companyType, companyType.GetTypes(), 0.75f, market);
                market.AddCompany(developer);
            }
            var runner = developer.ReleaseNow(type, category, date);
            Require(runner != null && !runner.TechLevels.ContainsKey("Network"), "the native pilot release provides an incompatible Local Build Runner");
            market.AddProduct(runner, mock: false);
            Debug.Log(Prefix + "SOFTWARE TESTING localBuildRunnerFixture=" + runner.ID);
        }

        private static bool IsTeamBuildServer(SoftwareProduct product)
        {
            return product.Type.Name == BuildAutomationType && product.Category.Name == TeamBuildCategory &&
                product.TechLevels.ContainsKey("Network") && product.Features.Any(feature => feature.Name == BuildQueue);
        }
    }
}
