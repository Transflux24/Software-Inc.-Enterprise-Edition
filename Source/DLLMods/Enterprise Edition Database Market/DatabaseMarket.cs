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
        private const string VideoEditor = "Video Editor";
        private const string BackupType = "Backup Software";
        private const string NetworkBackup = "Network Backup";
        private const string ProgrammingLanguage = "Programming Language";
        private const string SystemSpec = "System";
        private const string Network = "Network";
        private const string Graphics3D = "3D";
        private const string Editor3D = "3D Editor";
        private const string Editor3DDevelopers = "3D Editor Developers";
        private const string OperatingSystem = "Operating System";
        private const string Computer = "Computer";
        private const string Package = "Enterprise Edition Software";
        private static readonly string[] FirstComputerCapabilities = { Network, Graphics3D };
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
            { IdeType, RepositoryIntegration },
            { BackupType, NetworkBackup }
        };
        private static readonly Dictionary<string, string[]> CalendarFeatures = new Dictionary<string, string[]>
        {
            { InventoryType, new[] { SharedWarehouse, "Stock reservations", "Warehouse transfers" } },
            { ContactType, new[] { SharedContacts, "Contact ownership", "Team follow-up queue", "Change history" } },
            { ReportingType, new[] { SharedReporting, "Scheduled snapshots", "Shared report templates" } },
            { LogisticsType, new[] { SharedDispatch, "Shared dispatch board", "Warehouse handoff queue" } },
            { IdeType, new[] { RepositoryIntegration, "Change browser", "Merge conflict editor" } },
            { BackupType, new[] { NetworkBackup, "Workstation backup jobs", "Shared storage targets", "Failed-job queue" } }
        };
        private Harmony patches;

        public override void OnActivate()
        {
            if (patches != null) return;

            patches = new Harmony("enterprise-edition.database-market");
            try
            {
                patches.Patch(AccessTools.Method(typeof(SimulatedCompany), nameof(SimulatedCompany.ChooseOS)),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(ChooseCompatibleOS)));
                patches.Patch(AccessTools.Method(typeof(MarketSimulation), nameof(MarketSimulation.SimulateMonth)),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(PublishComputerBaselines)));
                patches.Patch(AccessTools.Method(typeof(SimulatedCompany), "PickReleaseDate"),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(PrioritizeFirstCapableComputerOS)));
                patches.Patch(AccessTools.Method(typeof(SimulatedCompany.ProductPrototype), nameof(SimulatedCompany.ProductPrototype.ToProduct)),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(PrepareSimulatedRelease)));
                patches.Patch(AccessTools.Method(typeof(SoftwareProduct), nameof(SoftwareProduct.Update)),
                    prefix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(CapRivalLicensedTechUpdate)));
                patches.Patch(AccessTools.Method(typeof(MarketSimulation), nameof(MarketSimulation.FixMarketRecognition)),
                    postfix: new HarmonyMethod(typeof(DatabaseMarketBehaviour), nameof(RepairRivalLicensedTechOnLoad)));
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
            patches?.Unpatch(AccessTools.Method(typeof(MarketSimulation), nameof(MarketSimulation.SimulateMonth)),
                HarmonyPatchType.Prefix, patches.Id);
            patches?.Unpatch(AccessTools.Method(typeof(SimulatedCompany), "PickReleaseDate"), HarmonyPatchType.Postfix, patches.Id);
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

            // The calendar sets availability independently of the project’s Network tech level.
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
                RecordReleasedTool(__instance, ProgrammingLanguage);
                return;
            }
            if (__instance.Type.Name == VideoEditor && __instance.Type.ModName == Package)
            {
                foreach (var feature in GetVideoToolFeatures(__instance.Features))
                    RecordReleasedTool(__instance, feature.Dependencies[0]);
                return;
            }
            if (__instance.Type.Name == AccountingType && __instance.Type.ModName == Package &&
                __instance.Features.Any(feature => feature.Name == SharedLedger)) RecordReleasedTool(__instance, DatabaseType);
            ApplyRivalToolBaseline(__instance, time);
            CompleteFirstCapableComputerOS(__instance, time);
        }

        private static void RecordReleasedTool(SimulatedCompany.ProductPrototype project, string type)
        {
            // Stock tool records come from fees paid during development. Keep the license when it cost nothing.
            if (project.Needs.TryGetValue(type, out var tool) && tool != null && !project.Tools.ContainsKey(tool))
                project.Tools.Add(tool, 0f);
        }

        private static void ApplyRivalToolBaseline(SimulatedCompany.ProductPrototype project, SDateTime time)
        {
            if (project.Type.Name == DatabaseType && project.Type.ModName == Package && project.Category.Name == ServerCategory &&
                project.Category.IsUnlocked(time.Year) && project.Category.Unlock is int serverUnlock)
                ApplyToolBaseline(project, Network, serverUnlock);
            else if (project.Type.Name == Editor3D && HasUnlocked3DEditorMarket(MarketSimulation.Active, time) &&
                project.Type.Unlock is int editorUnlock)
                ApplyToolBaseline(project, Graphics3D, editorUnlock);
        }

        private static void ApplyToolBaseline(SimulatedCompany.ProductPrototype project, string spec, int unlockYear)
        {
            if (project.DevCompany.IsPlayerOwned(onlyLocal: false) || !project.Techs.TryGetValue(spec, out var current) ||
                current.ActualYear >= unlockYear) return;

            // A launch can still carry pre-unlock technology from the stock AI's initial research estimate.
            var baseline = MarketSimulation.Active.TechLevels[spec].FirstOrDefault(level => level.ActualYear >= unlockYear);
            if (baseline != null && project.OSs != null && project.OSs.Length > 0 && project.OSs.All(os =>
                ProvidesSpecialization(os, spec) && os.TechLevels[spec].Year >= baseline.Year)) project.Techs[spec] = baseline;
        }

        private static IEnumerable<SpecFeature> GetVideoToolFeatures(IEnumerable<FeatureBase> features)
        {
            return features.OfType<SpecFeature>().Where(feature => feature.Dependencies.Length == 1);
        }

        private static IEnumerable<(string Spec, string ToolType)> GetRivalToolCaps(SoftwareProduct product)
        {
            if (!(product.DevCompany is SimulatedCompany) || product.Type.ModName != Package) yield break;
            if (product.Type.Name == FrameworkSdk) yield return (SystemSpec, ProgrammingLanguage);
            if (product.Type.Name == VideoEditor)
                foreach (var feature in GetVideoToolFeatures(product.Features))
                    yield return (feature.Spec, feature.Dependencies[0]);
        }

        private static TechLevel GetLicensedTechCap(SoftwareProduct product, string spec, string toolType)
        {
            foreach (var record in product.GetTools())
            {
                var tool = record.Item1;
                if (tool.Type.Name == toolType && tool.TechLevels.TryGetValue(spec, out var cap)) return cap;
            }
            return null;
        }

        private static void CapRivalLicensedTechUpdate(SoftwareProduct __instance, ref Dictionary<string, TechLevel> techs)
        {
            if (techs == null || techs.Count == 0) return;
            Dictionary<string, TechLevel> adjusted = null;
            foreach (var (spec, toolType) in GetRivalToolCaps(__instance))
            {
                if (!techs.TryGetValue(spec, out var requested) || !__instance.TechLevels.TryGetValue(spec, out var current)) continue;
                var cap = GetLicensedTechCap(__instance, spec, toolType);
                if (cap != null && requested.Year <= cap.Year && requested.Year > current.Year) continue;

                // The updater may reuse its proposal. Change only the copy passed to this release.
                if (adjusted == null) adjusted = new Dictionary<string, TechLevel>(techs, techs.Comparer);
                if (cap != null && cap.Year > current.Year && requested.Year > cap.Year) adjusted[spec] = cap;
                else adjusted.Remove(spec);
            }
            if (adjusted != null) techs = adjusted;
        }

        private static void RepairRivalLicensedTechOnLoad(MarketSimulation __instance)
        {
            foreach (var product in __instance.GetAllProducts(archived: true))
            {
                bool repaired = false;
                foreach (var (spec, toolType) in GetRivalToolCaps(product))
                {
                    if (!product.TechLevels.TryGetValue(spec, out var current)) continue;
                    var cap = GetLicensedTechCap(product, spec, toolType);
                    if (cap == null || current.Year <= cap.Year) continue;
                    product.TechLevels[spec] = cap;
                    repaired = true;
                }
                if (repaired) product.ReleaseRelevancy = Math.Min(product.ReleaseRelevancy, product.CalculateRelevancy());
            }
        }

        private static bool ServerDatabaseUnlocked(MarketSimulation market, SDateTime time)
        {
            return market.SoftwareTypes.TryGetValue(DatabaseType, out var database) && database.ModName == Package &&
                database.Categories.TryGetValue(ServerCategory, out var server) && server.IsUnlocked(time.Year);
        }

        private static bool HasUnlocked3DEditorMarket(MarketSimulation market, SDateTime time)
        {
            return market.CompanyTypes.ContainsKey(Editor3DDevelopers) &&
                market.SoftwareTypes.TryGetValue(Editor3D, out var editor) && !editor.Modded && editor.IsUnlocked(time.Year);
        }

        private static bool HasUnlockedComputerToolMarket(MarketSimulation market, string spec, SDateTime time)
        {
            return spec == Network ? ServerDatabaseUnlocked(market, time) : HasUnlocked3DEditorMarket(market, time);
        }

        private static SpecFeature FindComputerCapability(SoftwareType os, string spec)
        {
            return os.Features.Values.OfType<SpecFeature>().FirstOrDefault(feature => feature.Spec == spec && feature.IsCompatible(Computer));
        }

        private static void PublishComputerBaselines(MarketSimulation __instance, SDateTime time)
        {
            if (!__instance.SimulateCompanies || !__instance.SoftwareTypes.TryGetValue(OperatingSystem, out var os) || os.Modded ||
                !os.Categories.TryGetValue(Computer, out var computer)) return;

            foreach (string spec in FirstComputerCapabilities)
            {
                if (!HasUnlockedComputerToolMarket(__instance, spec, time) || !__instance.TechLevels.TryGetValue(spec, out var levels)) continue;
                var feature = FindComputerCapability(os, spec);
                if (feature?.Unlock is int unlock && feature.IsUnlocked(time.Year) && !feature.IsUnlocked(levels.Last(), computer))
                {
                    // Later technology levels still come from normal research.
                    __instance.AddTechLevel(spec, unlock - 1900, time);
                }
            }
        }

        private static bool IsRivalComputerOS(SoftwareType type, SoftwareCategory category, SimulatedCompany publisher)
        {
            return type.Name == OperatingSystem && !type.Modded && category.Name == Computer &&
                !publisher.IsPlayerOwned(onlyLocal: false);
        }

        private static void PrioritizeFirstCapableComputerOS(SimulatedCompany __instance, SoftwareType type, SoftwareCategory category,
            SDateTime time, ref SDateTime __result)
        {
            if (!IsRivalComputerOS(type, category, __instance)) return;
            foreach (string spec in FirstComputerCapabilities)
                PrioritizeFirstComputerCapability(type, spec, time, ref __result);
        }

        private static void PrioritizeFirstComputerCapability(SoftwareType type, string spec, SDateTime time, ref SDateTime release)
        {
            if (!(FindComputerCapability(type, spec)?.Unlock is int unlockYear)) return;
            var unlock = new SDateTime(unlockYear);
            if (time < unlock - 12 || time >= unlock + 18 || release < unlock) return;

            // Aim for October of the unlock year and leave four months for a project that starts later.
            var deadline = unlock + 9;
            var developmentEnd = time + 4;
            if (developmentEnd > deadline) deadline = developmentEnd;
            if (release <= deadline) return;

            var market = MarketSimulation.Active;
            if (!HasUnlockedComputerToolMarket(market, spec, unlock) ||
                market.GetAllProducts(archived: true).Any(product => IsPublicComputerCapability(product, spec)) ||
                market.Companies.Values.Where(company => !company.Bankrupt).SelectMany(company => company.Releases).Any(project =>
                    !project.Released && !project.InHouse && IsRivalComputerOS(project.Type, project.Category, project.DevCompany) &&
                    project.ReleaseDate >= unlock && project.ReleaseDate <= deadline && !project.IsInDeal())) return;

            release = deadline;
        }

        private static void CompleteFirstCapableComputerOS(SimulatedCompany.ProductPrototype project, SDateTime time)
        {
            if (!IsRivalComputerOS(project.Type, project.Category, project.DevCompany) || project.InHouse) return;
            foreach (string spec in FirstComputerCapabilities)
                CompleteFirstComputerCapability(project, spec, time);
        }

        private static void CompleteFirstComputerCapability(SimulatedCompany.ProductPrototype project, string spec, SDateTime time)
        {
            var market = MarketSimulation.Active;
            if (project.Techs.ContainsKey(spec) || !HasUnlockedComputerToolMarket(market, spec, time)) return;
            var feature = FindComputerCapability(project.Type, spec);
            if (feature == null || !feature.IsUnlocked(time.Year) ||
                market.GetAllProducts(archived: true).Any(product => IsPublicComputerCapability(product, spec)) ||
                market.Companies.Values.Any(company => company.Products.Any(product => IsPublicComputerCapability(product, spec)))) return;

            TechLevel tech = market.GetLatestTech(spec, time, project.Category, project.DevCompany);
            if (!feature.IsUnlocked(tech, project.Category))
                tech = market.TechLevels[spec].FirstOrDefault(level => feature.IsUnlocked(level, project.Category));
            if (tech == null) return;

            // The first eligible Computer OS release can use the public baseline.
            project.Techs.Add(spec, tech);
            project.Features = project.Features.Concat(new[] { feature }).ToArray();
        }

        private static void ChooseCompatibleOS(SimulatedCompany __instance, SoftwareType type, SDateTime time,
            ref SoftwareProduct[] __result)
        {
            if (__instance.IsPlayerOwned(onlyLocal: false)) return;
            if (type.Name == Editor3D && HasUnlocked3DEditorMarket(MarketSimulation.Active, time))
            {
                __result = PreferCapableOS(type, Graphics3D, time, __result);
                return;
            }
            if (type.ModName != Package || __instance.Categories.Count != 1 ||
                __instance.Categories[0].Key != type.Name) return;

            // A single incompatible OS invalidates the Network feature for the entire project.
            if (__result != null && __result.Length > 0 && __result.All(os => ProvidesSpecialization(os, Network))) return;
            if (NetworkCategories.TryGetValue(type.Name, out var networkCategory))
            {
                if (__instance.Categories[0].Value != networkCategory ||
                    !type.Categories.TryGetValue(networkCategory, out var category) || !category.IsUnlocked(time.Year)) return;
            }
            else if (!SharedBranches.TryGetValue(type.Name, out var branch) || !CanStartSharedProject(__instance, type, branch, time)) return;

            __result = PreferCapableOS(type, Network, time, __result);
        }

        private static SoftwareProduct[] PreferCapableOS(SoftwareType type, string spec, SDateTime time, SoftwareProduct[] proposed)
        {
            var compatible = proposed?.Where(os => ProvidesSpecialization(os, spec)).ToArray();
            if (compatible != null && compatible.Length > 0) return compatible;

            SoftwareProduct platform = MarketSimulation.Active.GetAllProducts(archived: false)
                .Where(product => product.Type.Name == OperatingSystem && type.SupportsOS(product.Category.Name) &&
                    !product.InHouse && ProvidesSpecialization(product, spec))
                .OrderByDescending(product => product.Sequel == null && (time - product.Release).Year < 5 && product.FairPrice(time))
                .ThenByDescending(product => product.PerceivedValue(time) * product.RealQuality)
                .FirstOrDefault();
            return platform != null ? new[] { platform } : proposed;
        }

        private static bool ProvidesSpecialization(SoftwareProduct product, string specialization)
        {
            return product.TechLevels.ContainsKey(specialization) &&
                product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == specialization);
        }

        private static bool IsPublicComputerCapability(SoftwareProduct product, string spec)
        {
            return product.Type.Name == OperatingSystem && product.Category.Name == Computer && !product.InHouse && ProvidesSpecialization(product, spec);
        }

        private static bool CanStartSharedProject(SimulatedCompany company, SoftwareType type, string branch, SDateTime time)
        {
            if (!type.Features.TryGetValue(branch, out var feature) || !(feature is SpecFeature shared) ||
                shared.Dependencies.Length > 1 || !shared.IsUnlocked(time.Year) ||
                company.Products.Any(product => product.Type == type && product.Features.Contains(shared)) ||
                company.Releases.Any(project => project.Type == type && project.Features.Contains(shared))) return false;

            return shared.Dependencies.Length == 0 || MarketSimulation.Active.GetAllProducts(archived: false).Any(product =>
                product.Type.Name == shared.Dependencies[0] && !product.InHouse && product.TechLevels.ContainsKey(Network) &&
                (time - product.Release).Year < 5 && product.FairPrice(time));
        }
    }
}
