using System;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string ReportingType = "Business Reporting Software";
        private const string ReportingCategory = "Business Reporting";
        private const string SharedReporting = "Shared Reporting";
        private const string SharedReportingProject = "Pilot Shared Reporting";
        private static readonly string[] ReportingProjects = { "Pilot Month-end Review", "Pilot Stock Review" };
        private static readonly string[][] ReportingBuilds =
        {
            new[] { "Period comparisons", "Variance columns", "Cross-file lookups" },
            new[] { "Stock movement summaries", "Stock aging", "Cross-file lookups" }
        };
        private static readonly string[] SharedReportingFeatures = { "Scheduled snapshots", "Shared report templates" };

        private static void VerifyBusinessReporting(MarketSimulation market, bool reload)
        {
            var reporting = market.SoftwareTypes[ReportingType];
            var category = reporting.Categories[ReportingCategory];
            var shared = (SpecFeature)reporting.Features[SharedReporting];
            var core = reporting.Features.Values.OfType<SpecFeature>().Where(feature => feature.IsForced(ReportingCategory)).ToArray();
            Require(reporting.Categories.Count == 1 && reporting.SubMarkets.SequenceEqual(new[] { "Finance", "Operations", "Customer Activity" }) &&
                reporting.IsUnlocked(80) && category.IsUnlocked(80), "business reporting has one retail category and three audiences in 1980");
            Require(core.Select(feature => feature.Spec).ToHashSet().SetEquals(new[] { "System", "2D" }) && core.Length == 2 &&
                reporting.GetNeeds(core, ReportingCategory).Length == 0, "file-based reporting has no source app license");
            Require(shared.Spec == "Network" && !shared.IsForced(ReportingCategory) && !shared.IsUnlocked(89) && shared.IsUnlocked(90) &&
                shared.Dependencies.SequenceEqual(new[] { DatabaseType }), "Shared Reporting opens in 1990 with one database license");
            VerifyInventoryMovementExport(market);

            var releases = market.GetAllProducts(archived: false).ToArray();
            var rivals = releases.Where(product => product.Type == reporting && !product.InHouse && !product.DevCompany.Player).ToArray();
            Require(rivals.Length > 0, "the reporting market has released rival products");
            bool networkEra = SDateTime.Now().RealYear >= 1990;
            string[] projects = networkEra ? new[] { SharedReportingProject } : ReportingProjects;
            if (networkEra)
            {
                var desktop = releases.FirstOrDefault(product => product.Type.Name == DatabaseType && product.Category.Name == DesktopCategory &&
                    !product.InHouse && !product.DevCompany.Player && !product.TechLevels.ContainsKey("Network"));
                Require(desktop != null, "the 1990 market offers a rival Desktop Database for the negative license test");
                VerifyRivalDatabaseDependency(market, reporting, ReportingCategory, shared, desktop, "REPORTING");
            }
            else
            {
                Require(rivals.All(product => !product.Features.Contains(shared) && !product.GetTools().Any()),
                    "the 1980 rival reports are file-based and use no tool licenses");
                Debug.Log(Prefix + "REPORTING 1980 rivals=" + rivals.Length + " sharedReportingLocked=true");
            }

            if (!reload)
            {
                if (networkEra)
                {
                    QueueSharedReporting();
                }
                else
                {
                    float monthEnd = QueueDesktopBusinessDesign(category, SharedReporting, ReportingProjects[0], ReportingBuilds[0], audience: 0);
                    float stock = QueueDesktopBusinessDesign(category, SharedReporting, ReportingProjects[1], ReportingBuilds[1], audience: 1);
                    Require(Math.Abs(monthEnd - stock) <= 1f, "both desktop reporting builds have comparable development budgets");
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects, physicalCopies: 100000);
            }

            for (int i = 0; i < projects.Length; i++)
            {
                var product = GameSettings.Instance.MyCompany.Products.Single(release => release.Name == projects[i]);
                var platforms = product.GetOSs().ToArray();
                Require(product.Type == reporting && product.Category == category && platforms.Length > 0 &&
                    platforms.All(os => os.Category.Name == "Computer"), product.Name + " shipped for Computer OS");
                if (networkEra)
                {
                    SoftwareProduct license = RequireServerLicense(product);
                    Require(!license.DevCompany.Player && product.GetTools().Count() == 1 && product.Features.Contains(shared) &&
                        SharedReportingFeatures.All(name => product.Features.Any(feature => feature.Name == name)) &&
                        platforms.All(os => os.TechLevels.ContainsKey("Network")) &&
                        product.TechLevels["Network"].Year <= license.TechLevels["Network"].Year,
                        "the shared reporting release kept both options and only its rival server license");
                    Debug.Log(Prefix + "TOOL Shared Reporting serverId=" + license.ID + " tech=" + license.TechLevels["Network"].ActualYear);
                }
                else
                {
                    Require(!product.Features.Contains(shared) && !product.GetTools().Any() &&
                        ReportingBuilds[i].All(name => product.Features.Any(feature => feature.Name == name)),
                        product.Name + " kept its desktop features and file-based toolchain");
                }
            }
            LogPaidSales(projects);
        }

        private static void VerifyInventoryMovementExport(MarketSimulation market)
        {
            var inventory = market.SoftwareTypes[InventoryType];
            var records = (SpecFeature)inventory.Features["Stock records"];
            Require(records.Spec == "System" && records.IsForced(InventoryCategory) && records.IsUnlocked(80) &&
                records.Dependencies.Length == 0 && records.Description.Contains("Export dated movements by item and location") &&
                inventory.Features.Values.Count(feature => feature is SubFeature && feature.Spec == "System") == 7,
                "movement export belongs to the existing stock records core and consumes no additional optional slot");
            Debug.Log(Prefix + "REPORTING inventoryMovementExport=core");
        }

        private static void QueueSharedReporting()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(ReportingType, ReportingCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            var shared = design.FeatureCards.Single(card => card.Feature.Name == SharedReporting);
            foreach (string option in SharedReportingFeatures)
            {
                SelectOnlyFeatures(design, new[] { option });
                Require(design.GetFeatures().OfType<SubFeature>().Select(feature => feature.Name).SequenceEqual(new[] { option }),
                    option + " is independently selectable within Shared Reporting");
            }

            SelectOnlyFeatures(design, SharedReportingFeatures.Concat(new[] { "Cross-file lookups" }).ToArray());
            RequirePlayerServerDatabase(design, shared);
            design.AutoBalanceSubmarkets();
            design.ProductName.text = SharedReportingProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);

            design.ShowWith(ReportingType, ReportingCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, SharedReportingFeatures);
            VerifyPlayerDesktopDatabaseRejected(design, design.FeatureCards.Single(card => card.Feature.Name == SharedReporting), "REPORTING");
        }
    }
}
