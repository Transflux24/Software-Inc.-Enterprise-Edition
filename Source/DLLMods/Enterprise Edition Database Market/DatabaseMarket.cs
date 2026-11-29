using System;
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
        private const string SoftwareTestingType = "Software Testing";
        private const string TeamTestServer = "Team Test Server";
        private const string IdeType = "IDE";
        private const string RepositoryIntegration = "Repository integration";
        private const string FrameworkSdk = "Framework SDK";
        private const string ProgrammingLanguage = "Programming Language";
        private const string SystemSpec = "System";
        private const string Network = "Network";
        private const string OperatingSystem = "Operating System";
        private const string Computer = "Computer";
        private const string Package = "Enterprise Edition Software";
        private static readonly Dictionary<string, string> NetworkCategories = new Dictionary<string, string>
        {
            { DatabaseType, ServerCategory },
            { VersionControlType, TeamRepository },
            { BuildAutomationType, TeamBuildServer },
            { SoftwareTestingType, TeamTestServer }
        };
        private static readonly Dictionary<string, string> RequiredToolFeatures = new Dictionary<string, string>
        {
            { BuildAutomationType, "Build queue" },
            { SoftwareTestingType, "Test queue" },
            { FrameworkSdk, "SDK libraries" }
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
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(PrepareSimulatedRelease)));
                patches.Patch(AccessTools.Method(typeof(SoftwareProduct), nameof(SoftwareProduct.Update)),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(CapRivalSdkUpdate)));
                patches.Patch(AccessTools.Method(typeof(MarketSimulation), nameof(MarketSimulation.FixMarketRecognition)),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(RepairRivalSdkTechOnLoad)));
                patches.Patch(AccessTools.Method(typeof(FeatureBase), nameof(FeatureBase.IsUnlocked),
                    new[] { typeof(TechLevel), typeof(SoftwareCategory) }),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(UnlockSharedFeaturesByDate)));
                patches.Patch(AccessTools.Method(typeof(DesignDocumentWindow), nameof(DesignDocumentWindow.FeatureToggle)),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(KeepRequiredToolLicenseVisible)));
                patches.Patch(AccessTools.Method(typeof(DesignDocumentWindow), "CheckValid"),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(CheckRequiredToolLicense)));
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
            patches?.Unpatch(AccessTools.Method(typeof(SoftwareProduct), nameof(SoftwareProduct.Update)),
                HarmonyPatchType.Prefix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(MarketSimulation), nameof(MarketSimulation.FixMarketRecognition)),
                HarmonyPatchType.Postfix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(FeatureBase), nameof(FeatureBase.IsUnlocked),
                new[] { typeof(TechLevel), typeof(SoftwareCategory) }), HarmonyPatchType.Postfix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(DesignDocumentWindow), nameof(DesignDocumentWindow.FeatureToggle)),
                HarmonyPatchType.Postfix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(DesignDocumentWindow), "CheckValid"), HarmonyPatchType.Prefix, patches.Id);
            patches = null;
        }

        private static void KeepRequiredToolLicenseVisible(DesignDocumentWindow __instance)
        {
            if (__instance.DisableFeatureUpdate) return;
            var feature = GetRequiredToolFeature(__instance);
            if (feature == null) return;

            var slot = __instance.NeedsList.FirstOrDefault(item => item.Value.Key == feature.Dependencies[0]);
            if (slot.Key == null || !__instance.NeedLabels.TryGetValue(slot.Key, out var label)) return;

            // Selecting a tool briefly clears the slot. Keep the required picker usable when its feature is disabled.
            slot.Key.gameObject.SetActive(true);
            label.SetActive(true);
            __instance.NeedsRect.gameObject.SetActive(true);
            __instance.NeedsLabel.SetActive(true);

            var card = __instance.FeatureCards.FirstOrDefault(candidate => candidate.Feature == feature);
            if (card != null && !card.MainToggle.isOn && card.Tech != null &&
                HasRequiredToolLicense(__instance, feature)) card.MainToggle.isOn = true;
        }

        private static bool CheckRequiredToolLicense(DesignDocumentWindow __instance, ref bool __result)
        {
            var feature = GetRequiredToolFeature(__instance);
            if (feature == null) return true;
            string supplierType = feature.Dependencies[0];
            if (HasRequiredToolLicense(__instance, feature) && __instance.GetFeatures().Contains(feature)) return true;

            string supplier = NetworkCategories.TryGetValue(supplierType, out var category) ? category : supplierType;
            string platform = feature.Spec == Network ? "a Network-capable Computer OS" : "a compatible Computer OS";
            WindowManager.Instance.ShowMessageBox(
                __instance.GetCategory().Name + " requires a " + supplier + " license and " + platform + ".",
                pausing: false, DialogWindow.DialogType.Error);
            __result = false;
            return false;
        }

        private static SpecFeature GetRequiredToolFeature(DesignDocumentWindow design)
        {
            var type = design.SelectedType;
            if (type?.ModName != Package || !RequiredToolFeatures.TryGetValue(type.Name, out var featureName) ||
                !type.Features.TryGetValue(featureName, out var feature) || !(feature is SpecFeature group) ||
                group.Dependencies.Length != 1) return null;
            var category = design.GetCategory(type);
            return category != null && group.IsCompatible(category.Name) && group.IsForced(category.Name) ? group : null;
        }

        private static bool HasRequiredToolLicense(DesignDocumentWindow design, SpecFeature feature)
        {
            string supplierType = feature.Dependencies[0];
            if (!design.GetNeeds(all: true).TryGetValue(supplierType, out var supplier) ||
                supplier?.Type.Name != supplierType || !ProvidesSpecialization(supplier, feature.Spec) ||
                (NetworkCategories.TryGetValue(supplierType, out var category) && supplier.Category.Name != category)) return false;

            var platforms = design.GetOSs();
            return platforms.Length > 0 && platforms.All(os => os.Type.Name == OperatingSystem &&
                os.Category.Name == Computer && ProvidesSpecialization(os, feature.Spec));
        }

        private static void UnlockSharedFeaturesByDate(FeatureBase __instance, TechLevel tech, SoftwareCategory cat, ref bool __result)
        {
            if (__instance.Spec != Network || cat?.Parent.ModName != Package || __instance.Software == null ||
                !CalendarFeatures.TryGetValue(__instance.Software, out var features) || !features.Contains(__instance.Name)) return;

            // The year gates the workflow. The licensed tool still caps Network technology.
            __result = tech != null && __instance.IsUnlocked(SDateTime.Now().Year);
        }

        private static bool IsFrameworkSdk(SoftwareType type)
        {
            return type.Name == FrameworkSdk && type.ModName == Package;
        }

        private static void PrepareSimulatedRelease(SimulatedCompany.ProductPrototype __instance, SDateTime time)
        {
            if (IsFrameworkSdk(__instance.Type))
            {
                // Stock tool records come from fees paid during development. Keep the actual license even when it cost nothing.
                if (__instance.Needs.TryGetValue(ProgrammingLanguage, out var language) && language != null &&
                    !__instance.Tools.ContainsKey(language)) __instance.Tools.Add(language, 0f);
                return;
            }
            CompleteFirstNetworkOS(__instance, time);
        }

        private static TechLevel GetSdkLanguageCap(SoftwareProduct sdk)
        {
            foreach (var tool in sdk.GetTools())
            {
                var language = tool.Item1;
                if (language.Type.Name == ProgrammingLanguage && language.TechLevels.TryGetValue(SystemSpec, out var cap)) return cap;
            }
            return null;
        }

        private static void CapRivalSdkUpdate(SoftwareProduct __instance, ref Dictionary<string, TechLevel> techs)
        {
            if (techs == null || !techs.TryGetValue(SystemSpec, out var requested) ||
                !(__instance.DevCompany is SimulatedCompany) || !IsFrameworkSdk(__instance.Type) ||
                !__instance.TechLevels.TryGetValue(SystemSpec, out var current)) return;

            var cap = GetSdkLanguageCap(__instance);
            if (cap != null && requested.Year <= cap.Year && requested.Year > current.Year) return;

            // Copy the proposal before changing it so only this release's System update is affected.
            techs = new Dictionary<string, TechLevel>(techs, techs.Comparer);
            if (cap != null && cap.Year > current.Year && requested.Year > cap.Year) techs[SystemSpec] = cap;
            else techs.Remove(SystemSpec);
        }

        private static void RepairRivalSdkTechOnLoad(MarketSimulation __instance)
        {
            foreach (var sdk in __instance.GetAllProducts(archived: true))
            {
                if (!(sdk.DevCompany is SimulatedCompany) || !IsFrameworkSdk(sdk.Type) ||
                    !sdk.TechLevels.TryGetValue(SystemSpec, out var current)) continue;

                var cap = GetSdkLanguageCap(sdk);
                if (cap == null || current.Year <= cap.Year) continue;
                sdk.TechLevels[SystemSpec] = cap;
                sdk.ReleaseRelevancy = Math.Min(sdk.ReleaseRelevancy, sdk.CalculateRelevancy());
            }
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
            return ProvidesSpecialization(product, Network);
        }

        private static bool ProvidesSpecialization(SoftwareProduct product, string specialization)
        {
            return product.TechLevels.ContainsKey(specialization) &&
                product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == specialization);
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
