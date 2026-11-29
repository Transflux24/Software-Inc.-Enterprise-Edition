using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string LogisticsType = "Logistics Software";
        private const string DispatchCategory = "Dispatch Management";
        private const string SharedDispatch = "Shared Dispatch";
        private const string ContractLogistics = "Logistics Application";
        private const string ContractDatabase = "Database management";
        private const string SharedDispatchProject = "Pilot Shared Dispatch";
        private static readonly string[] DispatchProjects = { "Pilot Dispatch Operations", "Pilot Route Planning" };
        private static readonly string[][] DispatchBuilds =
        {
            new[] { "Vehicle and driver scheduling", "Load planning", "Failed delivery queue" },
            new[] { "Multi-stop route planning", "Delivery windows", "Mileage estimates" }
        };
        private static readonly string[] SharedDispatchFeatures = { "Shared dispatch board", "Warehouse handoff queue" };

        private static void VerifyLogisticsSoftware(MarketSimulation market, bool reload)
        {
            var logistics = market.SoftwareTypes[LogisticsType];
            var category = logistics.Categories[DispatchCategory];
            var shared = (SpecFeature)logistics.Features[SharedDispatch];
            var core = logistics.Features.Values.OfType<SpecFeature>().Where(feature => feature.IsForced(DispatchCategory)).ToArray();
            Require(!logistics.OneClient && logistics.Categories.Count == 1 && logistics.IsUnlocked(80) && category.IsUnlocked(80) &&
                logistics.SubMarkets.SequenceEqual(new[] { "Dispatch", "Route Planning", "Delivery Control" }),
                "retail logistics has one category and three audiences in 1980");
            Require(core.Length == 2 && core.Select(feature => feature.Spec).ToHashSet().SetEquals(new[] { "System", "2D" }) &&
                logistics.GetNeeds(core, DispatchCategory).Length == 0, "desktop dispatch is independent of tool licenses");
            Require(shared.Spec == "Network" && !shared.IsForced(DispatchCategory) && !shared.IsUnlocked(89) && shared.IsUnlocked(90) &&
                shared.Dependencies.SequenceEqual(new[] { DatabaseType }), "Shared Dispatch opens in 1990 with one database license");
            VerifyManifestHandoff(market, logistics);
            var contractCategory = VerifyLogisticsContractCatalog(market, logistics);

            var releases = market.GetAllProducts(archived: false).ToArray();
            var rivals = releases.Where(product => product.Type == logistics && !product.InHouse && !product.DevCompany.Player).ToArray();
            Require(rivals.Length > 0, "the retail logistics market has released rival products");
            bool networkEra = SDateTime.Now().RealYear >= 1990;
            string[] projects = networkEra ? new[] { SharedDispatchProject } : DispatchProjects;
            if (networkEra)
            {
                var desktop = releases.FirstOrDefault(product => product.Type.Name == DatabaseType && product.Category.Name == DesktopCategory &&
                    !product.InHouse && !product.DevCompany.Player && !product.TechLevels.ContainsKey("Network"));
                Require(desktop != null, "the 1990 market offers a rival Desktop Database for the negative license test");
                VerifyRivalDatabaseDependency(market, logistics, DispatchCategory, shared, desktop, "LOGISTICS");
            }
            else
            {
                Require(rivals.All(product => !product.Features.Contains(shared) && !product.GetTools().Any()),
                    "the 1980 rival dispatch releases use no database license");
                Debug.Log(Prefix + "LOGISTICS 1980 rivals=" + rivals.Length + " sharedDispatchLocked=true");
            }

            if (!reload)
            {
                if (networkEra)
                {
                    QueueSharedDispatch();
                }
                else
                {
                    float dispatch = QueueDesktopBusinessDesign(category, SharedDispatch, DispatchProjects[0], DispatchBuilds[0], audience: 0);
                    float routes = QueueDesktopBusinessDesign(category, SharedDispatch, DispatchProjects[1], DispatchBuilds[1], audience: 1);
                    Require(Math.Abs(dispatch - routes) <= 1f, "both desktop logistics builds have comparable development budgets");
                }

                var contract = ContractWork.GenerateWork(contractCategory, difficulty: networkEra ? 0.96f : 0.60f, rep: 0.35f, hardware: false);
                VerifyLogisticsContractFeatures(contract, networkEra);
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects,
                    physicalCopies: 100000, contract: contract);
            }

            VerifyLogisticsContractResult(contractCategory, networkEra);
            for (int i = 0; i < projects.Length; i++)
            {
                var product = GameSettings.Instance.MyCompany.Products.Single(release => release.Name == projects[i]);
                var platforms = product.GetOSs().ToArray();
                Require(product.Type == logistics && product.Category == category && platforms.Length > 0 &&
                    platforms.All(os => os.Category.Name == "Computer"), product.Name + " shipped for Computer OS");
                if (networkEra)
                {
                    SoftwareProduct license = RequireServerLicense(product);
                    Require(!license.DevCompany.Player && product.GetTools().Count() == 1 && product.Features.Contains(shared) &&
                        SharedDispatchFeatures.All(name => product.Features.Any(feature => feature.Name == name)) &&
                        platforms.All(os => os.TechLevels.ContainsKey("Network")) &&
                        product.TechLevels["Network"].Year <= license.TechLevels["Network"].Year,
                        "the shared dispatch release kept both options and only its rival server license");
                    Debug.Log(Prefix + "TOOL Shared Dispatch serverId=" + license.ID + " tech=" + license.TechLevels["Network"].ActualYear);
                }
                else
                {
                    Require(!product.Features.Contains(shared) && !product.GetTools().Any() &&
                        DispatchBuilds[i].All(name => product.Features.Any(feature => feature.Name == name)),
                        product.Name + " kept its desktop features and local toolchain");
                }
            }
            LogPaidSales(projects);
        }

        private static void VerifyManifestHandoff(MarketSimulation market, SoftwareType logistics)
        {
            var inventory = market.SoftwareTypes[InventoryType];
            var pickLists = inventory.Features["Pick lists"];
            var shipments = (SpecFeature)logistics.Features["Shipment register"];
            Require(pickLists is SubFeature && pickLists.IsUnlocked(80) && pickLists.IsCompatible(InventoryCategory) &&
                pickLists.Description.Contains("dispatch manifest with order references, item codes, and packed quantities") &&
                inventory.Features.Values.Count(feature => feature is SubFeature && feature.Spec == "System") == 7 &&
                shipments.IsForced(DispatchCategory) && shipments.Dependencies.Length == 0 &&
                shipments.Description.Contains("import a delimited dispatch manifest"),
                "the existing Pick lists feature supplies the standalone retail shipment register's manifest format");
            Debug.Log(Prefix + "LOGISTICS inventoryManifestExport=pickLists");
        }

        private static SoftwareCategory VerifyLogisticsContractCatalog(MarketSimulation market, SoftwareType retail)
        {
            var stock = market.SoftwareTypes[ContractLogistics];
            var category = stock.Categories["Default"];
            var eligible = new List<SoftwareCategory>();
            HUD.Instance.contractWindow.FindCats(eligible, hardware: false);
            Require(!stock.Modded && stock.OneClient && stock.IsUnlocked(80) && eligible.Contains(category) &&
                eligible.All(candidate => candidate.Parent != retail), "the native contract board offers only the vanilla logistics category");
            var database = stock.Features[ContractDatabase];
            Require(stock.Features["Command line"].IsForced(category.Name) && !stock.Features["User interface"].IsForced(category.Name) &&
                !database.IsUnlocked(84) && database.IsUnlocked(85) && stock.GetNeeds(category.Name).Length == 0,
                "the stock command-line and interface features and the 1985 database gate are intact and license-free");
            return category;
        }

        private static void VerifyLogisticsContractFeatures(ContractWork contract, bool networkEra)
        {
            Require(!contract.Hardware && contract.Features.Any(feature => feature.Name == "Command line") &&
                contract.Features.Any(feature => feature.Name == ContractDatabase) == networkEra,
                "the generated vanilla contract has the era-appropriate features");
        }

        private static DesignDocument AcceptPilotContract(ContractWork contract, Actor founder)
        {
            var window = HUD.Instance.contractWindow;
            window.Show(toggle: false);
            window.DesignTeams.Add(founder.Team);
            window.DevTeams.Add(founder.Team);
            window.Contracts.Items.Add(contract);
            window.Contracts.UpdateActiveList();
            window.Contracts.Select(contract, keepInView: false);
            Require(window.Contracts.GetSelected<ContractWork>().SequenceEqual(new[] { contract }),
                "the vanilla logistics job is selectable on the contract board");
            string competency = DesignDocumentWindow.CheckCompetency(contract.Features,
                window.DesignTeams.Select(GameSettings.GetTeam), window.DevTeams.Select(GameSettings.GetTeam));
            Require(competency == null, "the pilot contract team meets the native requirements (" + competency + ")");
            Company company = GameSettings.Instance.MyCompany;
            double balance = company.Money;
            window.AcceptJobs();
            var project = company.WorkItems.OfType<DesignDocument>()
                .SingleOrDefault(work => work.Type == contract.SoftwareType && work.SoftwareName == contract.Company);
            Require(project != null && !window.Contracts.Items.Contains(contract), "the contract board accepted the job and created its design");
            Require(project.Needs.Count == 0, "the vanilla contract design has no tool license");
            Require(Math.Abs(company.Money - balance - contract.Initial) < 0.01, "the contract advance was posted to the company's balance");
            window.Window.Close();
            return project;
        }

        private static void VerifyLogisticsContractResult(SoftwareCategory category, bool networkEra)
        {
            var result = HUD.Instance.contractWindow.ContractResults.Items.OfType<ContractResult>()
                .Single(item => item.Contract.SoftwareCat == category);
            VerifyLogisticsContractFeatures(result.Contract, networkEra);
            Require(result.Status == ContractResult.ContractStatus.Fulfilled && result.MonthDiff <= 0 && result.Income > 0 &&
                GameSettings.Instance.MyCompany.Products.All(product => product.Type != category.Parent),
                "the vanilla logistics contract was fulfilled and paid without creating a retail product");
            Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                "CONTRACT Logistics Application status={0} databaseManagement={1} income={2:F2}",
                result.Status, networkEra, result.Income));
        }

        private static void QueueSharedDispatch()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(LogisticsType, DispatchCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            var shared = design.FeatureCards.Single(card => card.Feature.Name == SharedDispatch);
            foreach (string option in SharedDispatchFeatures)
            {
                SelectOnlyFeatures(design, new[] { option });
                Require(design.GetFeatures().OfType<SubFeature>().Select(feature => feature.Name).SequenceEqual(new[] { option }),
                    option + " is independently selectable within Shared Dispatch");
            }

            SelectOnlyFeatures(design, SharedDispatchFeatures.Concat(new[] { "Load planning" }).ToArray());
            RequirePlayerServerDatabase(design, shared);
            design.AutoBalanceSubmarkets();
            design.ProductName.text = SharedDispatchProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);

            design.ShowWith(LogisticsType, DispatchCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, SharedDispatchFeatures);
            VerifyPlayerDesktopDatabaseRejected(design, design.FeatureCards.Single(card => card.Feature.Name == SharedDispatch), "LOGISTICS");
        }
    }
}
