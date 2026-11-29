using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using UnityEngine;

namespace EnterpriseEdition.DatabaseMarket
{
    public sealed class DatabaseMarketMod : ModMeta
    {
        public override string Name => "Enterprise Edition Database Market";

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class DatabaseMarketBehaviour : ModBehaviour
    {
        private const string DatabaseType = "Database Software";
        private const string ServerCategory = "Server Database";
        private const string AccountingType = "Accounting Software";
        private const string SharedLedger = "Shared ledger";
        private const string InventoryType = "Inventory Software";
        private const string SharedWarehouse = "Shared Warehouse";
        private const string ContactType = "Contact Management Software";
        private const string SharedContacts = "Shared Contacts";
        private const string ReportingType = "Business Reporting Software";
        private const string SharedReporting = "Shared Reporting";
        private const string LogisticsType = "Logistics Software";
        private const string SharedDispatch = "Shared Dispatch";
        private const string VersionControlType = "Version Control Software";
        private const string TeamRepository = "Team Repository";
        private const string BuildAutomationType = "Build Automation";
        private const string TeamBuildServer = "Team Build Server";
        private const string BuildQueue = "Build queue";
        private const string IdeType = "IDE";
        private const string RepositoryIntegration = "Repository integration";
        private const string Network = "Network";
        private const string OperatingSystem = "Operating System";
        private const string Computer = "Computer";
        private const string Package = "Enterprise Edition Software";
        private static readonly Dictionary<string, string> NetworkCategories = new Dictionary<string, string>
        {
            { DatabaseType, ServerCategory },
            { VersionControlType, TeamRepository },
            { BuildAutomationType, TeamBuildServer }
        };
        private static readonly Dictionary<string, string> SharedBranches = new Dictionary<string, string>
        {
            { AccountingType, SharedLedger },
            { InventoryType, SharedWarehouse },
            { ContactType, SharedContacts },
            { ReportingType, SharedReporting },
            { LogisticsType, SharedDispatch },
            { IdeType, RepositoryIntegration }
        };
        private static readonly Dictionary<string, string[]> CalendarFeatures = new Dictionary<string, string[]>
        {
            { InventoryType, new[] { SharedWarehouse, "Stock reservations", "Warehouse transfers" } },
            { ContactType, new[] { SharedContacts, "Contact ownership", "Team follow-up queue", "Change history" } },
            { ReportingType, new[] { SharedReporting, "Scheduled snapshots", "Shared report templates" } },
            { LogisticsType, new[] { SharedDispatch, "Shared dispatch board", "Warehouse handoff queue" } },
            { IdeType, new[] { RepositoryIntegration, "Change browser", "Merge conflict editor" } }
        };
        private Harmony patches;

        public override void OnActivate()
        {
            if (patches != null) return;

            patches = new Harmony("enterprise-edition.database-market");
            try
            {
                patches.Patch(AccessTools.Method(typeof(SimulatedCompany), nameof(SimulatedCompany.ChooseOS)),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(ChooseNetworkOS)));
                patches.Patch(AccessTools.Method(typeof(SimulatedCompany.ProductPrototype), nameof(SimulatedCompany.ProductPrototype.ToProduct)),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(CompleteFirstNetworkOS)));
                patches.Patch(AccessTools.Method(typeof(FeatureBase), nameof(FeatureBase.IsUnlocked),
                    new[] { typeof(TechLevel), typeof(SoftwareCategory) }),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(UnlockSharedFeaturesByDate)));
                patches.Patch(AccessTools.Method(typeof(DesignDocumentWindow), nameof(DesignDocumentWindow.FeatureToggle)),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(KeepTeamBuildLicenseVisible)));
                patches.Patch(AccessTools.Method(typeof(DesignDocumentWindow), "CheckValid"),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(CheckTeamBuildLicense)));
            }
            catch
            {
                OnDeactivate();
                throw;
            }
        }

        public override void OnDeactivate()
        {
            patches?.Unpatch(AccessTools.Method(typeof(SimulatedCompany), nameof(SimulatedCompany.ChooseOS)),
                HarmonyPatchType.Postfix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(SimulatedCompany.ProductPrototype), nameof(SimulatedCompany.ProductPrototype.ToProduct)),
                HarmonyPatchType.Prefix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(FeatureBase), nameof(FeatureBase.IsUnlocked),
                new[] { typeof(TechLevel), typeof(SoftwareCategory) }), HarmonyPatchType.Postfix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(DesignDocumentWindow), nameof(DesignDocumentWindow.FeatureToggle)),
                HarmonyPatchType.Postfix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(DesignDocumentWindow), "CheckValid"), HarmonyPatchType.Prefix, patches.Id);
            patches = null;
        }

        private static void KeepTeamBuildLicenseVisible(DesignDocumentWindow __instance)
        {
            if (__instance.DisableFeatureUpdate || !IsTeamBuildDesign(__instance)) return;

            var slot = __instance.NeedsList.FirstOrDefault(item => item.Value.Key == VersionControlType);
            if (slot.Key == null || !__instance.NeedLabels.TryGetValue(slot.Key, out var label)) return;

            // Selecting a tool briefly clears the slot. Keep the required picker usable when its feature is disabled.
            slot.Key.gameObject.SetActive(true);
            label.SetActive(true);
            __instance.NeedsRect.gameObject.SetActive(true);
            __instance.NeedsLabel.SetActive(true);

            var queue = __instance.FeatureCards.FirstOrDefault(card => card.Feature.Name == BuildQueue);
            if (queue != null && !queue.MainToggle.isOn && queue.Tech != null && HasTeamBuildLicense(__instance)) queue.MainToggle.isOn = true;
        }

        private static bool CheckTeamBuildLicense(DesignDocumentWindow __instance, ref bool __result)
        {
            if (!IsTeamBuildDesign(__instance) ||
                (HasTeamBuildLicense(__instance) && __instance.GetFeatures().Any(feature => feature.Name == BuildQueue))) return true;

            WindowManager.Instance.ShowMessageBox("Team Build Server requires a Team Repository license and a Network-capable Computer OS.",
                pausing: false, DialogWindow.DialogType.Error);
            __result = false;
            return false;
        }

        private static bool IsTeamBuildDesign(DesignDocumentWindow design)
        {
            var type = design.SelectedType;
            return type?.Name == BuildAutomationType && type.ModName == Package && design.GetCategory(type)?.Name == TeamBuildServer;
        }

        private static bool HasTeamBuildLicense(DesignDocumentWindow design)
        {
            if (!design.GetNeeds(all: true).TryGetValue(VersionControlType, out var repository) ||
                repository?.Type.Name != VersionControlType || repository.Category.Name != TeamRepository ||
                !SupportsNetwork(repository)) return false;

            var platforms = design.GetOSs();
            return platforms.Length > 0 && platforms.All(os => os.Type.Name == OperatingSystem &&
                os.Category.Name == Computer && SupportsNetwork(os));
        }

        private static void UnlockSharedFeaturesByDate(FeatureBase __instance, TechLevel tech, SoftwareCategory cat, ref bool __result)
        {
            if (__instance.Spec != Network || cat?.Parent.ModName != Package || __instance.Software == null ||
                !CalendarFeatures.TryGetValue(__instance.Software, out var features) || !features.Contains(__instance.Name)) return;

            // The year gates the workflow. The licensed database still caps Network technology.
            __result = tech != null && __instance.IsUnlocked(SDateTime.Now().Year);
        }

        private static void CompleteFirstNetworkOS(SimulatedCompany.ProductPrototype __instance, SDateTime time)
        {
            if (__instance.Type.Name != OperatingSystem || __instance.Type.Modded || __instance.Category.Name != Computer ||
                __instance.InHouse || __instance.DevCompany.IsPlayerOwned(onlyLocal: false) || __instance.Techs.ContainsKey(Network)) return;

            var market = MarketSimulation.Active;
            if (!market.SoftwareTypes.TryGetValue(DatabaseType, out var database) || database.ModName != Package ||
                !database.Categories.TryGetValue(ServerCategory, out var server) || !server.IsUnlocked(time.Year)) return;

            var network = __instance.Type.Features.Values.OfType<SpecFeature>()
                .FirstOrDefault(feature => feature.Spec == Network && feature.IsCompatible(Computer));
            TechLevel tech = market.GetLatestTech(Network, time, __instance.Category, __instance.DevCompany);
            if (network == null || !network.IsUnlocked(tech, __instance.Category) ||
                market.GetAllProducts(archived: true).Any(IsPublicNetworkComputerOS) ||
                market.Companies.Values.Any(company => company.Products.Any(IsPublicNetworkComputerOS))) return;

            // Include stock Network in the first eligible rival Computer OS already due to ship.
            __instance.Techs.Add(Network, tech);
            __instance.Features = __instance.Features.Concat(new[] { network }).ToArray();
        }

        private static void ChooseNetworkOS(SimulatedCompany __instance, SoftwareType type, SDateTime time,
            ref SoftwareProduct[] __result)
        {
            if (type.ModName != Package || __instance.Categories.Count != 1 ||
                __instance.Categories[0].Key != type.Name ||
                __instance.IsPlayerOwned(onlyLocal: false)) return;

            // A single incompatible OS invalidates the Network feature for the entire project.
            if (__result != null && __result.Length > 0 && __result.All(SupportsNetwork)) return;
            if (NetworkCategories.TryGetValue(type.Name, out var networkCategory))
            {
                if (__instance.Categories[0].Value != networkCategory ||
                    !type.Categories.TryGetValue(networkCategory, out var category) || !category.IsUnlocked(time.Year)) return;
            }
            else if (!SharedBranches.TryGetValue(type.Name, out var branch) || !CanStartSharedProject(__instance, type, branch, time)) return;

            SoftwareProduct[] compatible = __result?.Where(SupportsNetwork).ToArray();
            if (compatible != null && compatible.Length > 0)
            {
                __result = compatible;
                return;
            }

            SoftwareProduct platform = MarketSimulation.Active.GetAllProducts(archived: false)
                .Where(product => product.Type.Name == OperatingSystem && type.SupportsOS(product.Category.Name) &&
                    !product.InHouse && SupportsNetwork(product))
                .OrderByDescending(product => product.Sequel == null && (time - product.Release).Year < 5 && product.FairPrice(time))
                .ThenByDescending(product => product.PerceivedValue(time) * product.RealQuality)
                .FirstOrDefault();
            if (platform != null) __result = new[] { platform };
        }

        private static bool SupportsNetwork(SoftwareProduct product)
        {
            return product.TechLevels.ContainsKey(Network) &&
                product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == Network);
        }

        private static bool IsPublicNetworkComputerOS(SoftwareProduct product)
        {
            return product.Type.Name == OperatingSystem && product.Category.Name == Computer && !product.InHouse && SupportsNetwork(product);
        }

        private static bool CanStartSharedProject(SimulatedCompany company, SoftwareType type, string branch, SDateTime time)
        {
            if (!type.Features.TryGetValue(branch, out var feature) || !(feature is SpecFeature shared) ||
                shared.Dependencies.Length != 1 || !shared.IsUnlocked(time.Year) ||
                company.Products.Any(product => product.Type == type && product.Features.Contains(shared)) ||
                company.Releases.Any(project => project.Type == type && project.Features.Contains(shared))) return false;

            return MarketSimulation.Active.GetAllProducts(archived: false).Any(product =>
                product.Type.Name == shared.Dependencies[0] && !product.InHouse && product.TechLevels.ContainsKey(Network) &&
                (time - product.Release).Year < 5 && product.FairPrice(time));
        }
    }
}
