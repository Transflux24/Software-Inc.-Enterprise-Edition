using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string FrameworkSdkType = "Framework SDK";
        private const string SystemsSdk = "Systems SDK";
        private const string DesktopSdk = "Desktop Application SDK";
        private const string NativeFrameworkName = "Pilot Desktop SDK Framework";
        private const string SystemsSdkProject = "Pilot Systems SDK";
        private const string FrameworkSourceProject = "Pilot Desktop SDK Framework Source";
        private const string MatchedBaselineProject = "Pilot Desktop SDK Matched Baseline";
        private const string MatchedReuseProject = "Pilot Desktop SDK Matched Reuse";
        private static readonly string[] SdkProjects = { SystemsSdkProject, FrameworkSourceProject, MatchedBaselineProject, MatchedReuseProject };
        private static readonly string[] SystemsSdkOptions = { "Configuration loading", "Service lifecycle", "Resource pools" };
        private static readonly string[] DesktopSdkOptions = { "Project scaffolds", "Reusable form controls", "Data binding" };

        private static void VerifyFrameworkSdk(MarketSimulation market, bool reload)
        {
            var sdk = market.SoftwareTypes[FrameworkSdkType];
            var systems = sdk.Categories[SystemsSdk];
            var desktop = sdk.Categories[DesktopSdk];
            var core = (SpecFeature)sdk.Features["SDK libraries"];
            Require(sdk.InHouse && sdk.IsUnlocked(80) && sdk.Categories.Count == 2 && systems.IsUnlocked(80) &&
                desktop.IsUnlocked(80) && sdk.SupportsOS("Computer"), "both framework SDK categories open on Computer OS in 1980");
            Require(core.Spec == "System" && core.IsForced(systems.Name) && core.IsForced(desktop.Name) &&
                core.Dependencies.SequenceEqual(new[] { LanguageType }), "both SDK cores require one Programming Language");
            VerifyRivalSdkCaps(market, systems, reload ? "reload" : "start");
            VerifyRivalSdkCaps(market, desktop, reload ? "reload" : "start");

            Company company = GameSettings.Instance.MyCompany;
            if (!reload)
            {
                RunMatchedSdkBuilds(market, company, systems, desktop);
                VerifyRivalSdkCaps(market, systems, "after sales");
                VerifyRivalSdkCaps(market, desktop, "after sales");
                VerifyRivalSdkUpdate(market, systems);
                VerifyRivalSdkUpdate(market, desktop);
            }

            var systemsProduct = company.Products.Single(product => product.Name == SystemsSdkProject);
            var source = company.Products.Single(product => product.Name == FrameworkSourceProject);
            var baseline = company.Products.Single(product => product.Name == MatchedBaselineProject);
            var reuse = company.Products.Single(product => product.Name == MatchedReuseProject);
            var framework = market.Frameworks.Single(item => item.Name == NativeFrameworkName);
            Require(systemsProduct.Category == systems && SystemsSdkOptions.All(name => systemsProduct.Features.Any(feature => feature.Name == name)),
                "the Systems SDK kept its category-specific features");
            var systemsLanguage = RequireSdkLanguage(systemsProduct);
            var desktopLanguage = RequireSdkLanguage(source);
            Require(systemsLanguage.Category.Name == "Systems" && desktopLanguage.Category.Name == "Application" &&
                baseline.Category == desktop && reuse.Category == desktop &&
                RequireSdkLanguage(baseline) == desktopLanguage && RequireSdkLanguage(reuse) == desktopLanguage,
                "the Systems SDK uses a Systems language and all three matched releases use the same Application language");
            Require(systemsProduct.TechLevels["System"].Year <= systemsLanguage.TechLevels["System"].Year &&
                new[] { source, baseline, reuse }.All(product => product.TechLevels["System"].Year <= desktopLanguage.TechLevels["System"].Year),
                "the player releases retain the System technology cap of their language licenses");
            Require(framework.Owner == company && framework.Category == desktop && framework.Type == sdk &&
                framework.GetActualRoyalty(company) == 0f && source.Framework == framework &&
                baseline.Framework == null && reuse.Framework == framework,
                "only the source and reuse releases link to the owned native framework");
            Require(source.Features.ToHashSet().SetEquals(baseline.Features) && source.Features.ToHashSet().SetEquals(reuse.Features) &&
                DesktopSdkOptions.All(name => reuse.Features.Any(feature => feature.Name == name)) &&
                source.Features.All(framework.Features.ContainsKey) &&
                source.GetOSs().ToHashSet().SetEquals(baseline.GetOSs()) && source.GetOSs().ToHashSet().SetEquals(reuse.GetOSs()) &&
                source.TechLevels["System"].Year == baseline.TechLevels["System"].Year &&
                source.TechLevels["System"].Year == reuse.TechLevels["System"].Year &&
                reuse.TechLevels["System"].Year <= framework.TechLevels["System"].Year,
                "matched releases retain the same feature scope, OS targets, and System technology");
            Debug.Log(Prefix + "TOOL Framework SDK systemsLanguageId=" + systemsLanguage.ID +
                " systemsLanguage=\"" + systemsLanguage.Name + "\" desktopLanguageId=" + desktopLanguage.ID +
                " desktopLanguage=\"" + desktopLanguage.Name + "\" nativeFrameworkId=" + framework.ID);
            LogPaidSales(SdkProjects);
        }

        private static IEnumerable<SoftwareProduct> RivalSdkReleases(MarketSimulation market, SoftwareCategory category)
        {
            return market.GetAllProducts(archived: false).Where(product =>
                product.Category == category && product.DevCompany is SimulatedCompany);
        }

        private static void VerifyRivalSdkCaps(MarketSimulation market, SoftwareCategory category, string phase)
        {
            var releases = RivalSdkReleases(market, category).ToArray();
            Require(releases.Length > 0, "rivals shipped " + category.Name + " by " + phase);
            foreach (var sdk in releases)
            {
                var language = RequireSdkLanguage(sdk);
                Require(sdk.TechLevels["System"].Year <= language.TechLevels["System"].Year,
                    sdk.Name + " in " + category.Name + " has System tech " + sdk.TechLevels["System"].ActualYear +
                    " within the " + language.Name + " cap of " + language.TechLevels["System"].ActualYear);
            }
            Debug.Log(Prefix + "FRAMEWORK SDK " + phase + " category=" + category.Name + " rivalReleases=" + releases.Length +
                " aboveLanguageCap=0");
        }

        private static void VerifyRivalSdkUpdate(MarketSimulation market, SoftwareCategory category)
        {
            var systemTech = market.TechLevels["System"];
            var oldest = systemTech.First();
            var latest = systemTech.Last();
            var sdk = RivalSdkReleases(market, category).FirstOrDefault(product =>
            {
                int licenseYear = RequireSdkLanguage(product).TechLevels["System"].Year;
                return oldest.Year < licenseYear && licenseYear < latest.Year;
            });
            Require(sdk != null, "the pilot has newer System tech than a rival " + category.Name + " language license");
            var language = RequireSdkLanguage(sdk);
            var cap = language.TechLevels["System"];
            var proposal = new Dictionary<string, TechLevel> { ["System"] = latest };
            var now = SDateTime.Now();
            int bugs = sdk.Bugss;

            // Exercise the stock product-update entry point with a proposal beyond the licensed language.
            sdk.TechLevels["System"] = oldest;
            sdk.Update(0, 1, proposal, now);
            Require(sdk.TechLevels["System"] == cap && sdk.Bugss == bugs + 1 && proposal["System"] == latest,
                category.Name + " can upgrade to its language cap and process bug changes");
            string version = sdk.Version;
            sdk.Update(0, 0, proposal, now);
            Require(sdk.TechLevels["System"] == cap && sdk.Version == version,
                category.Name + " ignores a technology-only update above its language cap");

            float fee = sdk.GetToolValue(language);
            sdk.RemoveTool(language);
            sdk.Update(1, 0, proposal, now);
            Require(sdk.TechLevels["System"] == cap && sdk.Bugss == bugs,
                category.Name + " can fix bugs with a missing legacy license record and blocks the unverifiable System upgrade");
            sdk.AddTool(language, fee);

            sdk.TechLevels["System"] = latest;
            market.FixMarketRecognition();
            Require(sdk.TechLevels["System"] == cap, category.Name + " repairs old above-cap technology during the stock load fixup");
            Debug.Log(Prefix + "FRAMEWORK SDK update category=" + category.Name + " requested=" + latest.ActualYear +
                " applied=" + cap.ActualYear + " bugFixPreserved=true missingLicenseBlocked=true legacyRepair=true");
        }

        private static void RunMatchedSdkBuilds(MarketSimulation market, Company company, SoftwareCategory systems, SoftwareCategory desktop)
        {
            var systemsDesign = QueueSdkDesign(systems, SystemsSdkProject, SystemsSdkOptions, "Systems", out _, checkMissingLicense: true);
            var seed = QueueSdkDesign(desktop, FrameworkSourceProject, DesktopSdkOptions, "Application", out var language,
                createFramework: true, checkMissingLicense: true);
            float seedEffort = seed.DevTime;
            var workstation = BuildTestWorkstation(out _);
            DevelopPilotProjects(new[] { systemsDesign, seed }, workstation: workstation);
            var framework = market.Frameworks.Single(item => item.Name == NativeFrameworkName);
            Require(framework.Owner == company && framework.Category == desktop, "the native release created the owned Desktop Application SDK framework");

            var design = HUD.Instance.docWindow;
            design.ShowWith(FrameworkSdkType, systems.Name);
            design.SelectFramework();
            Require(!design.FrameworkDialog.List.Items.Contains(framework), "the native picker excludes a desktop framework from the Systems SDK category");
            design.FrameworkDialog.Window.Close();
            design.Window.Close();

            var baseline = QueueSdkDesign(desktop, MatchedBaselineProject, DesktopSdkOptions, "Application", out _, exactLanguage: language);
            var reused = QueueSdkDesign(desktop, MatchedReuseProject, DesktopSdkOptions, "Application", out _,
                exactLanguage: language, framework: framework);
            Require(baseline.Framework == null && reused.Framework == framework && baseline.SequelTo == null && reused.SequelTo == null &&
                baseline.Needs[LanguageType] == language && reused.Needs[LanguageType] == language &&
                seed.TechLevels["System"].Year == baseline.TechLevels["System"].Year &&
                seed.TechLevels["System"].Year == reused.TechLevels["System"].Year &&
                seed.GetFeatures().ToHashSet().SetEquals(baseline.GetFeatures()) && seed.GetFeatures().ToHashSet().SetEquals(reused.GetFeatures()) &&
                seed.OSs.ToHashSet().SetEquals(baseline.OSs) && seed.OSs.ToHashSet().SetEquals(reused.OSs),
                "the matched projections share features, language, technology, and OSs with no sequel bonus");
            Require(seedEffort > baseline.DevTime && baseline.DevTime > reused.DevTime,
                "native framework creation adds upfront effort and native reuse reduces effort on the matched build");
            Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                "FRAMEWORK SDK effort create={0:F2} baseline={1:F2} reuse={2:F2} reuseSavings={3:P1} creationPremium={4:P1}",
                seedEffort, baseline.DevTime, reused.DevTime, 1f - reused.DevTime / baseline.DevTime, seedEffort / baseline.DevTime - 1f));
            DevelopPilotProjects(new[] { baseline, reused }, workstation: workstation);
            SellPilotReleases(market, SdkProjects, physicalCopies: 100000);
        }

        private static DesignDocument QueueSdkDesign(SoftwareCategory category, string name, string[] options, string languageCategory,
            out SoftwareProduct language, bool createFramework = false, SoftwareProduct exactLanguage = null,
            SoftwareFramework framework = null, bool checkMissingLicense = false)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(FrameworkSdkType, category.Name);
            SelectPilotComputerOS(design, needsNetwork: false);
            Require(design.GetCategory() == category && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                category.Name + " offers seven options");
            design.ProductName.text = name;
            if (checkMissingLicense)
            {
                ChoosePublicTool(design, LanguageType, _ => false);
                design.DevelopClick(false);
                Require(!GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>().Any(item => item.SoftwareName == name),
                    "the native develop button blocks an SDK without a Programming Language license");
                var blocker = WindowManager.Instance.GetFrontMostWindow();
                Require(blocker != null && blocker != design.Window, "the missing license displays a validation dialog");
                blocker.Close();
            }

            language = ChoosePublicTool(design, LanguageType, product =>
                (exactLanguage != null ? product == exactLanguage : product.Category.Name == languageCategory) &&
                product.TechLevels.ContainsKey("System"));
            Require(language != null && design.GetNeeds().Count == 1 && design.GetNeeds()[LanguageType] == language,
                "the native tool picker accepted the requested Programming Language");
            SelectOnlyFeatures(design, options);
            if (createFramework)
            {
                design.NewFrameworkToggle.isOn = true;
                design.NewFramework.text = NativeFrameworkName;
            }
            if (framework != null)
            {
                design.UseFrameworkToggle.isOn = true;
                design.SelectFramework();
                var picker = design.FrameworkDialog;
                picker.List.UpdateActiveList();
                Require(picker.List.ActualItems.Contains(framework), "the native picker offers the framework in its own category");
                picker.List.Select(framework, keepInView: false);
                picker.Finish();
                Require(design.Framework == framework, "the native framework picker applied the selected framework");
            }
            design.AutoBalanceSubmarkets();
            design.SelectDefaultPrice();
            RequireValidDesign(design);
            design.DevelopNow(null, instaDevelop: false);
            var project = GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>().Single(item => item.SoftwareName == name);
            Require(project.Needs.Count == 1 && project.Needs[LanguageType] == language &&
                project.TechLevels["System"].Year <= language.TechLevels["System"].Year &&
                project.CreateFramework == (createFramework ? NativeFrameworkName : null),
                "the SDK design retained its license, technology cap, and framework creation setting");
            return project;
        }

        private static SoftwareProduct RequireSdkLanguage(SoftwareProduct sdk)
        {
            var tools = sdk.GetTools().Select(tool => tool.Item1).ToArray();
            Require(tools.Length == 1 && tools[0].Type.Name == LanguageType && tools[0].TechLevels.ContainsKey("System") &&
                sdk.TechLevels.ContainsKey("System") && sdk.Features.Contains(sdk.Type.Features["SDK libraries"]),
                sdk.Name + " shipped SDK libraries with one Programming Language license");
            return tools[0];
        }
    }
}
