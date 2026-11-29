using System;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string ContactType = "Contact Management Software";
        private const string ContactCategory = "Contact Management";
        private const string SharedContacts = "Shared Contacts";
        private const string SharedContactProject = "Pilot Shared Contacts";
        private static readonly string[] ContactProjects = { "Pilot Follow-up Contacts", "Pilot Mailing Contacts" };
        private static readonly string[][] ContactBuilds =
        {
            new[] { "Contact groups", "Interaction history", "Follow-up reminders" },
            new[] { "Contact import and export", "Saved mailing filters", "Address labels" }
        };
        private static readonly string[] SharedContactFeatures = { "Contact ownership", "Team follow-up queue", "Change history" };

        private static void VerifyContactManagement(MarketSimulation market, bool reload)
        {
            var contacts = market.SoftwareTypes[ContactType];
            var category = contacts.Categories[ContactCategory];
            var shared = (SpecFeature)contacts.Features[SharedContacts];
            var core = contacts.Features.Values.OfType<SpecFeature>().Where(feature => feature.IsForced(ContactCategory)).ToArray();
            Require(contacts.Categories.Count == 1 && contacts.SubMarkets.SequenceEqual(new[] { "Organization", "Follow-up", "Mailing" }) &&
                contacts.IsUnlocked(80) && category.IsUnlocked(80), "contact management has one retail category and three audiences in 1980");
            Require(core.Select(feature => feature.Spec).ToHashSet().SetEquals(new[] { "System", "2D" }) && core.Length == 2 &&
                contacts.GetNeeds(core, ContactCategory).Length == 0, "the required desktop contact core has no tool dependency");
            Require(shared.Spec == "Network" && !shared.IsForced(ContactCategory) && !shared.IsUnlocked(89) && shared.IsUnlocked(90) &&
                shared.Dependencies.SequenceEqual(new[] { DatabaseType }), "Shared Contacts is optional and unlocks in 1990 with a database license");

            var releases = market.GetAllProducts(archived: false).ToArray();
            var rivals = releases.Where(product => product.Type == contacts && !product.InHouse && !product.DevCompany.Player).ToArray();
            Require(rivals.Length > 0, "the contact management market has released rival products");
            bool networkEra = SDateTime.Now().RealYear >= 1990;
            string[] projects = networkEra ? new[] { SharedContactProject } : ContactProjects;
            if (networkEra)
            {
                var desktop = releases.FirstOrDefault(product => product.Type.Name == DatabaseType && product.Category.Name == DesktopCategory &&
                    !product.InHouse && !product.DevCompany.Player && !product.TechLevels.ContainsKey("Network"));
                Require(desktop != null, "the 1990 market offers a rival Desktop Database for the negative license test");
                VerifyRivalDatabaseDependency(market, contacts, ContactCategory, shared, desktop, "CONTACTS");
            }
            else
            {
                Require(rivals.All(product => !product.Features.Contains(shared) && !product.GetTools().Any()),
                    "no 1980 rival contact release uses Shared Contacts or a database license");
                Debug.Log(Prefix + "CONTACTS 1980 rivals=" + rivals.Length + " sharedContactsLocked=true");
            }

            if (!reload)
            {
                if (networkEra)
                {
                    QueueSharedContacts();
                }
                else
                {
                    float followup = QueueDesktopBusinessDesign(category, SharedContacts, ContactProjects[0], ContactBuilds[0], audience: 1);
                    float mailing = QueueDesktopBusinessDesign(category, SharedContacts, ContactProjects[1], ContactBuilds[1], audience: 2);
                    Require(Math.Abs(followup - mailing) <= 1f, "both desktop contact builds have comparable development budgets");
                }
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), projects, physicalCopies: 100000);
            }

            for (int i = 0; i < projects.Length; i++)
            {
                var product = GameSettings.Instance.MyCompany.Products.Single(release => release.Name == projects[i]);
                var platforms = product.GetOSs().ToArray();
                Require(product.Type == contacts && product.Category == category && platforms.Length > 0 &&
                    platforms.All(os => os.Category.Name == "Computer"), product.Name + " shipped for Computer OS");
                if (networkEra)
                {
                    SoftwareProduct license = RequireServerLicense(product);
                    Require(!license.DevCompany.Player && product.Features.Contains(shared) &&
                        SharedContactFeatures.All(name => product.Features.Any(feature => feature.Name == name)) &&
                        platforms.All(os => os.TechLevels.ContainsKey("Network")) &&
                        product.TechLevels["Network"].Year <= license.TechLevels["Network"].Year,
                        "the shared contact release kept all three network features and its rival server technology cap");
                    Debug.Log(Prefix + "TOOL Shared Contacts serverId=" + license.ID + " tech=" + license.TechLevels["Network"].ActualYear);
                }
                else
                {
                    Require(!product.Features.Contains(shared) && !product.GetTools().Any() &&
                        ContactBuilds[i].All(name => product.Features.Any(feature => feature.Name == name)),
                        product.Name + " kept its desktop features and independent toolchain");
                }
            }
            LogPaidSales(projects);
        }

        private static void QueueSharedContacts()
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(ContactType, ContactCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            var shared = design.FeatureCards.Single(card => card.Feature.Name == SharedContacts);
            foreach (string option in SharedContactFeatures)
            {
                SelectOnlyFeatures(design, new[] { option });
                Require(design.GetFeatures().OfType<SubFeature>().Select(feature => feature.Name).SequenceEqual(new[] { option }),
                    option + " is independently selectable within Shared Contacts");
            }

            SelectOnlyFeatures(design, SharedContactFeatures.Concat(new[] { "Contact groups" }).ToArray());
            RequirePlayerServerDatabase(design, shared);
            design.AutoBalanceSubmarkets();
            design.ProductName.text = SharedContactProject;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);

            design.ShowWith(ContactType, ContactCategory);
            SelectPilotComputerOS(design, needsNetwork: true);
            SelectOnlyFeatures(design, SharedContactFeatures);
            VerifyPlayerDesktopDatabaseRejected(design, design.FeatureCards.Single(card => card.Feature.Name == SharedContacts), "CONTACTS");
        }
    }
}
