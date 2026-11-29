using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string DatabaseType = "Database Software";
        private const string DesktopCategory = "Desktop Database";
        private const string ServerCategory = "Server Database";
        private const string Ledger = "Shared ledger";
        private const string Permissions = "Role permissions";
        private const string AuditTrail = "Audit trail";
        private const string DesktopDatabaseProject = "Pilot Desktop Database";
        private const string ServerDatabaseProject = "Pilot Server Database";
        private const string SharedAccountingProject = "Pilot Shared Accounting";
        private static readonly string[] DesktopDatabaseBuild = { "Saved queries", "Forms designer", "Report builder" };
        private static readonly string[] ServerDatabaseBuild = { "Indexes", "Query optimization", "Scheduled backups" };

        private static void VerifyDatabaseSoftware(MarketSimulation market, bool reload)
        {
            SoftwareType database = market.SoftwareTypes[DatabaseType];
            SoftwareType accounting = market.SoftwareTypes[AccountingType];
            var shared = (SpecFeature)accounting.Features[Ledger];
            Require(database.Categories.Count == 2 && shared.Spec == "Network" && !shared.IsForced("Default") &&
                shared.Dependencies.SequenceEqual(new[] { DatabaseType }), "accounting has one optional network database license");
            Require(database.Categories[DesktopCategory].IsUnlocked(80) && !database.Categories[ServerCategory].IsUnlocked(84) &&
                database.Categories[ServerCategory].IsUnlocked(85) && !shared.IsUnlocked(84) && shared.IsUnlocked(85),
                "desktop databases are available in 1980 and shared accounting and server databases unlock in 1985");

            var available = market.GetAllProducts(archived: false).Where(product => product.Type == database && !product.InHouse).ToArray();
            var desktops = available.Where(product => product.Category.Name == DesktopCategory).ToArray();
            Require(desktops.Length > 0 && desktops.All(product => !product.TechLevels.ContainsKey("Network")),
                "released desktop databases provide no Network technology");

            bool networkEra = SDateTime.Now().RealYear >= 1985;
            string[] names = networkEra ? new[] { DesktopDatabaseProject, ServerDatabaseProject, SharedAccountingProject }
                : new[] { DesktopDatabaseProject };
            if (networkEra)
                VerifyRivalDatabases(market, database, accounting, shared, desktops[0]);
            else
            {
                Require(available.All(product => product.Category.Name != ServerCategory), "server databases are absent in 1980");
                Require(market.TechLevels["Network"].All(level => level.ActualYear < 1985) &&
                    !market.GetAllProducts(archived: true).Any(IsNetworkComputerOS), "the Network baseline and Computer OS support are still locked in 1980");
                Require(market.GetAllProducts(archived: false).All(product => product.Type != accounting || !product.Features.Contains(shared)),
                    "no 1980 rival accounting product uses a shared ledger");
                Debug.Log(Prefix + "DATABASE 1980 desktop available; server and shared ledger locked");
            }

            if (!reload)
            {
                if (!networkEra)
                {
                    var design = HUD.Instance.docWindow;
                    design.ShowWith(AccountingType, "Default");
                    Require(design.FeatureCards.All(card => card.Feature != shared || !card.MainToggle.interactable),
                        "the player cannot select Shared ledger in 1980");
                    design.Window.Close();
                }
                QueueDatabaseDesign(DesktopDatabaseProject, DesktopCategory, DesktopDatabaseBuild);
                if (networkEra)
                {
                    QueueDatabaseDesign(ServerDatabaseProject, ServerCategory, ServerDatabaseBuild);
                    TestPlayerDatabasePicker();
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), names,
                    physicalCopies: 100000);
            }

            var products = GameSettings.Instance.MyCompany.Products;
            SoftwareProduct desktop = products.Single(product => product.Name == DesktopDatabaseProject);
            Require(desktop.Type == database && desktop.Category.Name == DesktopCategory &&
                !desktop.TechLevels.ContainsKey("Network") && desktop.GetOSs().Any(os => os.Category.Name == "Computer") &&
                DesktopDatabaseBuild.All(name => desktop.Features.Any(feature => feature.Name == name)),
                "the desktop database shipped with its selected local features");
            if (networkEra)
            {
                SoftwareProduct server = products.Single(product => product.Name == ServerDatabaseProject);
                Require(IsNetworkDatabase(server) && ServerDatabaseBuild.All(name => server.Features.Any(feature => feature.Name == name)),
                    "the server database shipped with Network and its selected features");
                SoftwareProduct sharedRelease = products.Single(item => item.Name == SharedAccountingProject);
                SoftwareProduct license = RequireServerLicense(sharedRelease);
                Require(!license.DevCompany.Player, "the shared accounting release used a rival supplier");
                Require(sharedRelease.Features.Contains(shared) && sharedRelease.Features.Any(feature => feature.Name == Permissions) &&
                    sharedRelease.Features.Any(feature => feature.Name == AuditTrail), "the shared accounting release retained permissions and audit trail");
                Debug.Log(Prefix + "TOOL Shared ledger serverId=" + license.ID + " tech=" + license.TechLevels["Network"].ActualYear);
            }
            LogPaidSales(names);
        }

        private static void VerifyRivalDatabases(MarketSimulation market, SoftwareType database, SoftwareType accounting,
            SpecFeature shared, SoftwareProduct desktop)
        {
            var released = market.GetAllProducts(archived: false).ToArray();
            var servers = released.Where(product => product.Type == database && product.Category.Name == ServerCategory &&
                !product.InHouse && !product.DevCompany.Player).ToArray();
            var history = market.GetAllProducts(archived: true).ToArray();
            var firstServer = history.Where(product => IsNetworkDatabase(product) && !product.DevCompany.Player && !product.InHouse)
                .OrderBy(product => product.Release.ToInt()).FirstOrDefault();
            var computerOSs = released.Where(product => product.Type.Name == "Operating System" && product.Category.Name == "Computer").ToArray();
            var firstNetworkOS = history.Where(IsNetworkComputerOS).OrderBy(product => product.Release.ToInt()).FirstOrDefault();
            var serverDevelopers = market.Companies.Values.Where(company => company.Categories.Any(specialty =>
                specialty.Key == DatabaseType && specialty.Value == ServerCategory)).ToArray();
            Debug.Log(Prefix + "DATABASE market serverReleases=" + servers.Length + " networkCapable=" + servers.Count(IsNetworkDatabase) +
                " firstRivalServer=" + (firstServer == null ? "none" : firstServer.Release.ToCompactString()) +
                " firstRivalServerNetworkTech=" + (firstServer == null ? "none" : firstServer.TechLevels["Network"].ActualYear.ToString()) +
                " firstNetworkComputerOS=" + (firstNetworkOS == null ? "none" : firstNetworkOS.Release.ToCompactString()) +
                " networkComputerOSs=" + computerOSs.Count(IsNetworkComputerOS) + "/" + computerOSs.Length +
                " serverDevelopers=" + serverDevelopers.Length + " prototypes=" + serverDevelopers.Sum(company => company.Releases.Count));
            var unlock = new SDateTime(1985);
            Require(firstNetworkOS != null && firstNetworkOS.Release >= unlock && firstNetworkOS.Release.RealYear <= 1986,
                "the first public Network-capable Computer OS ships in 1985 or 1986");
            Require(firstServer != null && firstServer.Release >= firstNetworkOS.Release && firstServer.Release.RealYear <= 1986,
                "the first rival Server Database follows the Network-capable Computer OS by the end of 1986");
            int serverLag = SDateTime.GetMonthsFlat(firstNetworkOS.Release, firstServer.Release);
            Debug.Log(Prefix + "DATABASE timing networkMonthsAfterUnlock=" + SDateTime.GetMonthsFlat(unlock, firstNetworkOS.Release) +
                " serverMonthsAfterUnlock=" + SDateTime.GetMonthsFlat(unlock, firstServer.Release) + " serverMonthsAfterOS=" + serverLag);
            Require(servers.Length > 0 && servers.All(server => IsNetworkDatabase(server) && server.TechLevels["Network"].ActualYear >= 1985),
                "public rival server databases supply Network technology at or above the 1985 baseline");
            VerifyRivalDatabaseDependency(market, accounting, "Default", shared, desktop, "DATABASE");
        }

        private static bool IsNetworkComputerOS(SoftwareProduct product)
        {
            return product.Type.Name == "Operating System" && product.Category.Name == "Computer" && !product.InHouse &&
                product.TechLevels.ContainsKey("Network") && product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == "Network");
        }

        private static void VerifyRivalDatabaseDependency(MarketSimulation market, SoftwareType consumer, string categoryName,
            SpecFeature shared, SoftwareProduct desktop, string logLabel)
        {
            var sharedProducts = market.GetAllProducts(archived: false).Where(product => product.Type == consumer && !product.DevCompany.Player &&
                product.Features.Contains(shared)).ToArray();
            var rivals = market.Companies.Values.Where(company => !company.Bankrupt &&
                company.Categories.Any(specialty => specialty.Key == consumer.Name)).ToArray();
            var sharedProjects = rivals.SelectMany(company => company.Releases).Where(project => project.Type == consumer &&
                !project.Released && project.Features.Contains(shared)).ToArray();
            foreach (SoftwareProduct product in sharedProducts) RequireServerLicense(product);
            foreach (var project in sharedProjects)
            {
                Require(project.Needs.TryGetValue(DatabaseType, out var tool) && IsNetworkDatabase(tool),
                    project.Name + " started development with a networked server database");
            }

            var rival = rivals.FirstOrDefault() ?? market.Companies.Values.First(company => !company.Bankrupt && !company.Player);
            SDateTime now = SDateTime.Now();
            var selection = rival.ChooseNeeds(consumer, categoryName, now);
            if (!selection.TryGetValue(DatabaseType, out var selectedDatabase) || !IsNetworkDatabase(selectedDatabase))
            {
                var servers = market.GetAllProducts(archived: false).Where(product => !product.InHouse && IsNetworkDatabase(product)).ToArray();
                int eligible = servers.Count(product => (now - product.Release).Year < 5 && product.FairPrice(now));
                throw new InvalidOperationException("the native rival tool selector needs a licensable server database for " + shared.Name +
                    " (public servers=" + servers.Length + ", current and fairly priced=" + eligible +
                    ", selected=" + (selectedDatabase?.Category.Name ?? "none") + ")");
            }
            var category = consumer.Categories[categoryName];
            var platforms = rival.ChooseOS(consumer, now);
            if (platforms == null || platforms.Length == 0 || !consumer.GetValidSpecs(platforms).Contains("Network"))
            {
                // A rival already in the shared market may target a different OS for its next desktop project.
                platforms = sharedProjects.FirstOrDefault()?.OSs ?? sharedProducts.FirstOrDefault()?.GetOSs().ToArray();
            }
            if (rivals.Length == 0 && (platforms == null || platforms.Length == 0 || !consumer.GetValidSpecs(platforms).Contains("Network")))
            {
                // An older market can lose every specialist. Exercise the native design against a public compatible OS.
                platforms = market.GetAllProducts(archived: false).Where(IsNetworkComputerOS).Take(1).ToArray();
            }
            Require(platforms != null && platforms.Length > 0 && consumer.GetValidSpecs(platforms).Contains("Network"),
                "the rival " + shared.Name + " design targets a computer OS with Network");
            var validSpecs = consumer.GetValidSpecs(platforms);
            var desktopOnly = new Dictionary<string, SoftwareProduct> { { DatabaseType, desktop } };
            var serverTech = SimulatedCompany.PickTechs(category, now, selection, null, rival);
            var desktopTech = SimulatedCompany.PickTechs(category, now, desktopOnly, null, rival);
            var target = new[] { 0.4, 0.2, 0.4 };
            var withServer = consumer.GenerateFeatures(1f, category, selection, serverTech, validSpecs, now, target, new System.Random(24));
            var withDesktop = consumer.GenerateFeatures(1f, category, desktopOnly, desktopTech, validSpecs, now, target, new System.Random(24));
            Require(withServer != null && withServer.Contains(shared), "rival feature generation accepts the server database");
            Require(withDesktop != null && withDesktop.All(feature => feature.Spec != "Network"),
                "rival feature generation retains the desktop design and drops " + shared.Name + " with only a desktop database");
            Debug.Log(Prefix + logLabel + " rivals sharedReleases=" + sharedProducts.Length +
                " sharedInDevelopment=" + sharedProjects.Length + " desktopRejected=true");
        }

        private static void QueueDatabaseDesign(string name, string category, string[] build)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(DatabaseType, category);
            Require(design.GetCategory().Name == category && design.FeatureCards.Sum(card => card.SubFeatures.Count) == 7,
                category + " shows seven selectable features");
            SelectPilotComputerOS(design, needsNetwork: category == ServerCategory);
            SelectOnlyFeatures(design, build);
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }

        private static void TestPlayerDatabasePicker()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(AccountingType, "Default");
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, new[] { "Bank reconciliation", AuditTrail });
            FeatureCard shared = design.FeatureCards.Single(card => card.Feature.Name == Ledger);
            Require(design.GetFeatures().Any(feature => feature.Name == AuditTrail) &&
                !design.GetFeatures().Any(feature => feature.Name == Permissions), "audit trail is selectable without role permissions");
            SelectFeature(design, Permissions);

            RequirePlayerServerDatabase(design, shared);
            design.ProductName.text = SharedAccountingProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);

            design.ShowWith(AccountingType, "Default");
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, new[] { AuditTrail });
            shared = design.FeatureCards.Single(card => card.Feature.Name == Ledger);
            VerifyPlayerDesktopDatabaseRejected(design, shared, "DATABASE");
        }

        private static void RequirePlayerServerDatabase(DesignDocumentWindow design, FeatureCard shared)
        {
            var server = ChoosePublicTool(design, DatabaseType, IsNetworkDatabase);
            design.GetNeeds().TryGetValue(DatabaseType, out var selected);
            Require(server != null && selected == server &&
                shared.MainToggle.isOn && shared.Tech.Year <= server.TechLevels["Network"].Year,
                "the player picker accepts a rival server and caps " + shared.Feature.Name + " technology (picked=" + server?.Name +
                ", pickedTech=" + server?.TechLevels["Network"].ActualYear + ", selected=" + selected?.Name +
                ", enabled=" + shared.MainToggle.isOn + ", featureTech=" + shared.Tech?.ActualYear + ")");
        }

        private static void VerifyPlayerDesktopDatabaseRejected(DesignDocumentWindow design, FeatureCard shared, string logLabel)
        {
            Require(shared.MainToggle.isOn, shared.Feature.Name + " is selected before testing the desktop database");
            var desktop = ChoosePublicTool(design, DatabaseType, product => product.Category.Name == DesktopCategory);
            if (desktop != null)
            {
                Require(!shared.MainToggle.isOn && !shared.MainToggle.interactable &&
                    !design.GetFeatures().Any(feature => feature.Spec == "Network") && !design.GetNeeds().ContainsKey(DatabaseType),
                    "selecting a desktop database disables " + shared.Feature.Name + " and drops its database requirement");
            }
            design.Window.Close();
            Debug.Log(Prefix + logLabel + " player serverAccepted=true desktopRejected=true desktopListed=" + (desktop != null));
        }

        private static SoftwareProduct ChoosePublicTool(DesignDocumentWindow design, string type, Func<SoftwareProduct, bool> matches,
            bool includePlayer = false)
        {
            var slot = design.NeedsList.Single(item => item.Value.Key == type).Key;
            slot.onClick.Invoke();
            var picker = HUD.Instance.GetProductWindow("DesignDoc");
            var product = picker.ProductList.ActualItems.OfType<SoftwareProduct>()
                .FirstOrDefault(item => !item.InHouse && (includePlayer || !item.DevCompany.Player) && matches(item));
            if (product != null)
            {
                picker.ProductList.Select(product, keepInView: false);
                picker.PressOK();
            }
            else
            {
                picker.Window.Close();
            }
            return product;
        }

        private static void SelectPilotComputerOS(DesignDocumentWindow design, bool needsNetwork, string extraSpec = null)
        {
            string category = design.GetCategory().Name;
            var required = design.FeatureCards.Where(card => card.Feature.IsForced(category))
                .Select(card => (FeatureBase)card.Feature).ToArray();
            bool Suitable(SoftwareProduct os) => os.Category.Name == "Computer" &&
                SoftwareType.OSDependenciesMet(os, required) &&
                (!needsNetwork || os.TechLevels.ContainsKey("Network")) &&
                (extraSpec == null || os.TechLevels.ContainsKey(extraSpec));

            if (design.CurrentPage == 0) design.ChangePage(1);
            // Advanced designs require every selected OS to support a given feature.
            design.OSList.Selected.Clear();
            for (int index = 0; index < design.OSList.Items.Count; index++)
            {
                if (design.OSList.Items[index] is SoftwareProduct os && !Suitable(os))
                    design.OSList.Selected.Add(index);
            }
            design.RemoveOS();
            if (design.GetOSs().Length > 0) return;

            design.AddOS();
            var picker = HUD.Instance.GetProductWindow("DesignDoc");
            var selectedOS = picker.ProductList.ActualItems.OfType<SoftwareProduct>().Where(Suitable)
                .OrderByDescending(product => product.Userbase).First();
            picker.ProductList.Select(selectedOS, keepInView: false);
            Require(picker.ProductList.GetSelected<SoftwareProduct>().Contains(selectedOS), "the operating system picker selected " + selectedOS.Name);
            picker.PressOK();
            Require(design.GetOSs().Contains(selectedOS), "the design targets " + selectedOS.Name);
        }

        private static SoftwareProduct RequireServerLicense(SoftwareProduct product)
        {
            var tools = product.GetTools().Where(tool => tool.Item1.Type.Name == DatabaseType).ToArray();
            Require(tools.Length == 1 && IsNetworkDatabase(tools[0].Item1), product.Name + " licenses exactly one networked server database (recorded=" +
                string.Join(", ", tools.Select(tool => tool.Item1.Category.Name + " " + tool.Item1.Name)) + ")");
            return tools[0].Item1;
        }

        private static bool IsNetworkDatabase(SoftwareProduct product)
        {
            return product.Type.Name == DatabaseType && product.Category.Name == ServerCategory && product.TechLevels.ContainsKey("Network");
        }
    }
}
