using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string BackupType = "Backup Software";
        private const string BackupCategory = "Backup";
        private const string LocalBackup = "Local Backup";
        private const string NetworkBackup = "Network Backup";
        private const string PilotLocalBackup = "Pilot Local Backup";
        private const string PilotNetworkBackup = "Pilot Network Backup";
        private static readonly string[] LocalBackupOptions = { "Folder selection", "Scheduled copies", "Version retention", "Selective restore" };
        private static readonly string[] NetworkBackupOptions = { "Workstation backup jobs", "Shared storage targets", "Failed-job queue" };

        private static void VerifyBackupSoftware(MarketSimulation market, bool reload)
        {
            var backup = market.SoftwareTypes[BackupType];
            var category = backup.Categories[BackupCategory];
            var local = (SpecFeature)backup.Features[LocalBackup];
            var network = (SpecFeature)backup.Features[NetworkBackup];
            Require(backup.Categories.Count == 1 && backup.SupportsOS("Computer") && !backup.SupportsOS("Console") &&
                !backup.IsUnlocked(79) && backup.IsUnlocked(80), "the single Backup market opens on Computer OS in 1980");
            Require(local.Spec == "System" && local.IsForced(category.Name) && local.Dependencies.Length == 0 &&
                network.Spec == "Network" && !network.IsForced(category.Name) && network.Dependencies.Length == 0 &&
                !network.IsUnlocked(89) && network.IsUnlocked(90) && market.IsOSBacked("Network"),
                "local backup needs no tool and the optional Network group adds only a 1990 platform requirement");

            int year = SDateTime.Now().RealYear;
            bool networkEra = year >= 1990;
            string[] names = networkEra ? new[] { PilotLocalBackup, PilotNetworkBackup } : new[] { PilotLocalBackup };
            if (!reload)
            {
                var systems = market.GetAllProducts(archived: false).Where(product => product.Type.Name == "Operating System" &&
                    product.Category.Name == "Computer" && !product.InHouse).OrderByDescending(product => product.Userbase).ToArray();
                var localOS = systems.FirstOrDefault(os => !os.TechLevels.ContainsKey("Network"));
                var networkOS = systems.FirstOrDefault(IsNetworkComputerOS);
                if (year <= 1990) Require(localOS != null, "the early market has a public Computer OS without Network");
                if (networkEra) Require(networkOS != null, "the market has a Network-capable Computer OS");
                var designs = new List<DesignDocument> { QueueBackupDesign(PilotLocalBackup, localOS ?? networkOS, LocalBackupOptions,
                    networkAvailable: networkEra && localOS == null, networkSelected: false) };
                if (networkEra)
                {
                    var rival = market.Companies.Values.FirstOrDefault(competitor => competitor.Type.Name == "Backup Software Developers");
                    Require(rival != null, "the market has a rival backup developer");
                    VerifyRivalBackupDesign(backup, category, network, rival, localOS, networkOS);
                    designs.Add(QueueBackupDesign(PilotNetworkBackup, networkOS, LocalBackupOptions.Concat(NetworkBackupOptions).ToArray(),
                        networkAvailable: true, networkSelected: true));
                    Debug.Log(Prefix + "BACKUP effort local=" + designs[0].DevTime + " network=" + designs[1].DevTime);
                }
                DevelopAndSell(market, designs, names, physicalCopies: 100000);
            }

            var company = GameSettings.Instance.MyCompany;
            foreach (string name in names)
            {
                var product = company.Products.Single(release => release.Name == name);
                bool isNetwork = name == PilotNetworkBackup;
                var platform = product.GetOSs().Single();
                var options = isNetwork ? LocalBackupOptions.Concat(NetworkBackupOptions) : LocalBackupOptions;
                Require(product.Type == backup && product.Category == category && product.Features.Contains(local) &&
                    product.Features.Contains(network) == isNetwork && product.TechLevels.ContainsKey("Network") == isNetwork &&
                    product.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(options) && !product.GetTools().Any(),
                    name + " retained its features and license-free toolchain");
                Require(isNetwork ? IsNetworkComputerOS(platform) && product.Submarkets[2] == product.Submarkets.Max() :
                    platform.Category.Name == "Computer" && (year > 1990 || !platform.TechLevels.ContainsKey("Network")),
                    name + " retained its platform and Network Backup serves fleets");
                Debug.Log(Prefix + $"TOOL {name} osId={platform.ID} licenses=0 network={isNetwork} networkTech=" +
                    (isNetwork ? product.TechLevels["Network"].ActualYear.ToString() : "none"));
            }

            foreach (var product in market.GetAllProducts(archived: true).Where(product => product.Type == backup &&
                !product.DevCompany.Player && product.Features.Contains(network)))
            {
                Require(product.Release.RealYear >= 1990, "no rival ships Network Backup before 1990");
                if (!product.Archived) VerifyRivalNetworkBackup(product);
            }
            LogPaidSales(names);
        }

        private static DesignDocument QueueBackupDesign(string name, SoftwareProduct platform, string[] options,
            bool networkAvailable, bool networkSelected)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(BackupType, BackupCategory);
            if (design.CurrentPage == 0) design.ChangePage(1);
            SelectExactPilotPlatform(design, name, platform);
            var branch = design.FeatureCards.Single(card => card.Feature.Name == NetworkBackup);
            Require(branch.MainToggle.interactable == networkAvailable, "the native design offers Network Backup only in its era on a Network-capable OS");
            SelectOnlyFeatures(design, options);
            Require(design.GetNeeds().Count == 0 && branch.MainToggle.isOn == networkSelected, name + " has no licenses");
            return QueuePreparedCreativeDesign(design, name, options);
        }

        private static void VerifyRivalBackupDesign(SoftwareType backup, SoftwareCategory category, SpecFeature network,
            SimulatedCompany rival, SoftwareProduct localOS, SoftwareProduct networkOS)
        {
            var now = SDateTime.Now();
            var needs = rival.ChooseNeeds(backup, category.Name, now);
            Require(needs.Count == 0, "the native rival tool picker has no required licenses");
            var techs = SimulatedCompany.PickTechs(category, now, needs, null, rival);
            var marketFocus = new[] { 0.1, 0.1, 0.8 };
            var capable = backup.GenerateFeatures(2f, category, needs, techs, backup.GetValidSpecs(new[] { networkOS }), now, marketFocus, new System.Random(1));
            Require(capable != null && capable.Contains(network), "native rival design accepts a Network-capable OS for Network Backup");
            if (localOS != null)
            {
                var local = backup.GenerateFeatures(2f, category, needs, techs, backup.GetValidSpecs(new[] { localOS }), now, marketFocus, new System.Random(1));
                Require(local != null && !local.Contains(network), "the same rival workflow rejects a non-Network OS for Network Backup");
            }
            Debug.Log(Prefix + "BACKUP rivalDesign networkAccepted=true licenses=0 " +
                (localOS == null ? "noNonNetworkOS=true" : "localRejected=true"));
        }

        private static void VerifyRivalNetworkBackup(SoftwareProduct product)
        {
            var platforms = product.GetOSs().ToArray();
            Require(product.Release.RealYear >= 1990 && platforms.Length > 0 && platforms.All(IsNetworkComputerOS) &&
                product.TechLevels.ContainsKey("Network") && !product.GetTools().Any(),
                product.Name + " ships Network Backup in its era on compatible platforms without a tool license");
        }

        private static void VerifyNaturalRivalBackup(MarketSimulation market, bool networkEra)
        {
            var type = market.SoftwareTypes[BackupType];
            var branch = type.Features[NetworkBackup];
            var date = SDateTime.Now();
            for (int month = 0; month <= 36; month++)
            {
                var rivals = market.GetAllProducts(archived: false).Where(product => product.Type == type && !product.InHouse &&
                    !product.DevCompany.Player && product.Features.Contains(branch) == networkEra).ToArray();
                if (rivals.Length > 0)
                {
                    var first = rivals.OrderBy(product => product.Release.ToInt()).First();
                    if (networkEra) VerifyRivalNetworkBackup(first);
                    else Require(!first.TechLevels.ContainsKey("Network") && !first.GetTools().Any(), "rival Local Backup needs no tool or Network tech");
                    Debug.Log(Prefix + $"BACKUP firstRival network={networkEra} date={first.Release.ToCompactString()} monthsAfterReload={month} licenses=0");
                    return;
                }
                if (month == 36) break;
                date += new SDateTime(0, 1, 0);
                SimulateMarketMonth(market, date);
            }
            Require(false, "a rival releases the backup build within three simulated years of reload");
        }
    }
}
