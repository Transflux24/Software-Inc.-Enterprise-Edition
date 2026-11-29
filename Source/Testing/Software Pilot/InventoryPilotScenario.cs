using System;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string InventoryType = "Inventory Software";
        private const string InventoryCategory = "Inventory Management";
        private const string SharedWarehouse = "Shared Warehouse";
        private const string Reservations = "Stock reservations";
        private const string Transfers = "Warehouse transfers";
        private const string WarehouseProject = "Pilot Shared Warehouse";
        private static readonly string[] InventoryProjects = { "Pilot Purchasing Inventory", "Pilot Fulfillment Inventory" };
        private static readonly string[][] InventoryBuilds =
        {
            new[] { "Purchase orders", "Reorder alerts", "Stocktake reconciliation" },
            new[] { "Bin locations", "Pick lists", "Backorder queue" }
        };

        private static void VerifyInventorySoftware(MarketSimulation market, bool reload)
        {
            SoftwareType inventory = market.SoftwareTypes[InventoryType];
            var category = inventory.Categories[InventoryCategory];
            var shared = (SpecFeature)inventory.Features[SharedWarehouse];
            var core = inventory.Features.Values.OfType<SpecFeature>().Where(feature => feature.IsForced(InventoryCategory)).ToArray();
            Require(inventory.Categories.Count == 1 && inventory.SubMarkets.SequenceEqual(new[] { "Purchasing", "Stock Control", "Fulfillment" }) &&
                inventory.IsUnlocked(80) && category.IsUnlocked(80), "inventory has one retail category and three audiences in 1980");
            Require(core.Select(feature => feature.Spec).ToHashSet().SetEquals(new[] { "System", "2D" }) && core.Length == 2 &&
                inventory.GetNeeds(core, InventoryCategory).Length == 0, "the required desktop inventory core does not need a tool license");
            Require(shared.Spec == "Network" && !shared.IsForced(InventoryCategory) && !shared.IsUnlocked(89) && shared.IsUnlocked(90) &&
                shared.Dependencies.SequenceEqual(new[] { DatabaseType }), "Shared Warehouse is optional and unlocks in 1990 with a database license");

            var releases = market.GetAllProducts(archived: false).ToArray();
            var rivals = releases.Where(product => product.Type == inventory && !product.InHouse && !product.DevCompany.Player).ToArray();
            Require(rivals.Length > 0, "rival inventory products are available");
            bool networkEra = SDateTime.Now().RealYear >= 1990;
            string[] projects = networkEra ? new[] { WarehouseProject } : InventoryProjects;

            if (networkEra)
            {
                var desktop = releases.FirstOrDefault(product => product.Type.Name == DatabaseType && product.Category.Name == DesktopCategory &&
                    !product.InHouse && !product.DevCompany.Player && !product.TechLevels.ContainsKey("Network"));
                Require(desktop != null, "the 1990 market offers a rival desktop database for the negative license test");
                VerifyRivalDatabaseDependency(market, inventory, InventoryCategory, shared, desktop, "INVENTORY");
            }
            else
            {
                Require(rivals.All(product => !product.Features.Contains(shared) && !product.GetTools().Any()),
                    "no 1980 rival inventory release uses Shared Warehouse or a database license");
                Debug.Log(Prefix + "INVENTORY 1980 rivals=" + rivals.Length + " sharedWarehouseLocked=true");
            }

            if (!reload)
            {
                if (networkEra)
                {
                    QueueSharedWarehouse();
                }
                else
                {
                    float purchasing = QueueDesktopBusinessDesign(category, SharedWarehouse, InventoryProjects[0], InventoryBuilds[0], audience: 0);
                    float fulfillment = QueueDesktopBusinessDesign(category, SharedWarehouse, InventoryProjects[1], InventoryBuilds[1], audience: 2);
                    Require(Math.Abs(purchasing - fulfillment) <= 1f, "both inventory builds have comparable development budgets");
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects, physicalCopies: 100000);
            }

            for (int i = 0; i < projects.Length; i++)
            {
                var product = GameSettings.Instance.MyCompany.Products.Single(release => release.Name == projects[i]);
                Require(product.Type == inventory && product.Category == category && product.GetOSs().Any() &&
                    product.GetOSs().All(os => os.Category.Name == "Computer"), product.Name + " shipped for Computer OS");
                if (networkEra)
                {
                    SoftwareProduct license = RequireServerLicense(product);
                    Require(!license.DevCompany.Player && product.Features.Contains(shared) &&
                        product.Features.Any(feature => feature.Name == Reservations) && product.Features.Any(feature => feature.Name == Transfers) &&
                        product.TechLevels["Network"].Year <= license.TechLevels["Network"].Year,
                        "the shared warehouse release kept both network features and its rival server technology cap");
                    Debug.Log(Prefix + "TOOL Shared Warehouse serverId=" + license.ID + " tech=" + license.TechLevels["Network"].ActualYear);
                }
                else
                {
                    Require(!product.Features.Contains(shared) && !product.GetTools().Any() &&
                        InventoryBuilds[i].All(name => product.Features.Any(feature => feature.Name == name)),
                        product.Name + " kept its selected desktop features and independent toolchain");
                }
            }
            LogPaidSales(projects);
        }

        private static void VerifyNaturalRivalSharedRelease(MarketSimulation market, string software, string branch, string logKey)
        {
            var type = market.SoftwareTypes[software];
            var shared = type.Features[branch];
            var date = SDateTime.Now();
            for (int month = 0; month <= 48; month++)
            {
                var releases = market.GetAllProducts(archived: true).Where(product => product.Type == type &&
                    !product.DevCompany.Player && product.Features.Contains(shared)).ToArray();
                if (releases.Length > 0)
                {
                    foreach (var product in releases) RequireServerLicense(product);
                    var first = releases.OrderBy(product => product.Release.ToInt()).First();
                    Debug.Log(Prefix + logKey + "=" + first.Release.ToCompactString() +
                        " licensedServerId=" + RequireServerLicense(first).ID);
                    return;
                }

                if (month < 48)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }
            Require(false, "a rival releases " + branch + " with a server database within four simulated years of reload");
        }

        private static float QueueDesktopBusinessDesign(SoftwareCategory category, string shared, string name, string[] choices, int audience)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(category.Parent.Name, category.Name);
            Require(design.FeatureCards.Where(card => card.Feature.IsForced(category.Name)).Sum(card => card.SubFeatures.Count) == 7 &&
                design.FeatureCards.All(card => card.Feature.Name != shared || !card.MainToggle.interactable),
                "the 1980 design offers seven desktop features and locks " + shared);
            SelectPilotComputerOS(design, needsNetwork: false);
            SelectOnlyFeatures(design, choices);
            design.AutoBalanceSubmarkets();
            double[] targeting = design.GetSubmarkets();
            Require(targeting.Where((value, index) => index != audience).All(value => value < targeting[audience]),
                name + " primarily targets its intended audience");
            var features = design.GetFeatures();
            Require(features.Count(feature => feature is SubFeature) == choices.Length && design.GetNeeds().Count == 0,
                "the desktop design selects only its three optional features with no license");
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
            return features.Sum(feature => feature.DevTime);
        }

        private static void QueueSharedWarehouse()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(InventoryType, InventoryCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, new[] { "Bin locations", "Pick lists", Transfers });
            var shared = design.FeatureCards.Single(card => card.Feature.Name == SharedWarehouse);
            Require(design.GetFeatures().Any(feature => feature.Name == Transfers) &&
                !design.GetFeatures().Any(feature => feature.Name == Reservations), "transfers is selectable without reservations");
            shared.SubFeatures.Single(feature => feature.Key.Name == Transfers).Value.isOn = false;
            SelectFeature(design, Reservations);
            Require(design.GetFeatures().Any(feature => feature.Name == Reservations) &&
                !design.GetFeatures().Any(feature => feature.Name == Transfers), "reservations is selectable without transfers");
            SelectFeature(design, Transfers);
            RequirePlayerServerDatabase(design, shared);
            design.AutoBalanceSubmarkets();
            design.ProductName.text = WarehouseProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);

            design.ShowWith(InventoryType, InventoryCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, new[] { Reservations, Transfers });
            VerifyPlayerDesktopDatabaseRejected(design, design.FeatureCards.Single(card => card.Feature.Name == SharedWarehouse), "INVENTORY");
        }
    }
}
