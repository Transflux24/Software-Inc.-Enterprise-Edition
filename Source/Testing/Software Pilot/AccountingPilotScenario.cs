using System;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string AccountingType = "Accounting Software";
        private static readonly string[] AccountingProjects = { "Pilot Billing Ledger", "Pilot Reporting Ledger" };
        private static readonly string[][] AccountingBuilds =
        {
            new[] { "Customer invoicing", "Customer statements", "Recurring journal entries" },
            new[] { "Bank reconciliation", "Profit and loss report", "Balance sheet" }
        };

        private static void VerifyDesktopAccounting(MarketSimulation market, bool reload)
        {
            SoftwareType accounting;
            Require(market.SoftwareTypes.TryGetValue(AccountingType, out accounting) &&
                accounting.Modded && accounting.ModName == "Enterprise Edition Software" && accounting.IsUnlocked(80),
                "Enterprise Edition desktop Accounting Software is available in 1980");
            Require(accounting.Categories.Count == 1 && accounting.SubMarkets.SequenceEqual(
                new[] { "Bookkeeping", "Billing", "Reporting" }), "desktop accounting uses one market with three audiences");
            var core = accounting.Features.Values.OfType<SpecFeature>().Where(group => group.IsForced("Default")).ToArray();
            Require(core.Length == 2 && core.All(group => group.Spec != "Network") &&
                accounting.GetNeeds(core, "Default").Length == 0,
                "the required desktop groups use a local toolchain");
            var rivals = market.GetAllProducts(archived: false).Count(product =>
                product.Type == accounting && !product.InHouse && !product.DevCompany.Player);
            Require(rivals > 0, "the Accounting market has a released rival product");
            Debug.Log(Prefix + "ACCOUNTING rivals=" + rivals);

            if (!reload)
            {
                float billingBudget = QueueAccountingDesign(AccountingProjects[0], AccountingBuilds[0], audience: 1);
                float reportingBudget = QueueAccountingDesign(AccountingProjects[1], AccountingBuilds[1], audience: 2);
                Require(Math.Abs(billingBudget - reportingBudget) <= 1f, "both presets use comparable development budgets");
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), AccountingProjects,
                    physicalCopies: 100000);
            }

            for (int i = 0; i < AccountingProjects.Length; i++)
            {
                SoftwareProduct product = GameSettings.Instance.MyCompany.Products.Single(release => release.Name == AccountingProjects[i]);
                Require(product.Type == accounting && product.Category.Name == "Default" &&
                    product.GetOSs().Any(os => os.Category.Name == "Computer"), product.Name + " shipped for a computer OS");
                Require(AccountingBuilds[i].All(name => product.Features.Any(feature => feature.Name == name)) &&
                    !product.GetTools().Any(), product.Name + " kept its selected features and independent toolchain");
            }
            LogPaidSales(AccountingProjects);
        }

        private static float QueueAccountingDesign(string name, string[] choices, int audience)
        {
            DesignDocumentWindow design = HUD.Instance.docWindow;
            design.ShowWith(AccountingType, "Default");
            var core = design.FeatureCards.Where(card => card.Feature.IsForced("Default")).ToArray();
            Require(core.Sum(card => card.SubFeatures.Count) == 7, "the desktop project shows seven local feature choices");
            Require(core.Length == 2, "the local books and desktop interface form the required core");
            SelectOnlyFeatures(design, choices);
            var features = design.GetFeatures();
            Require(features.Count(feature => feature is SubFeature) == choices.Length, "the desktop design selects only its three optional features");
            double[] targeting = design.GetSubmarkets();
            int otherAudience = audience == 1 ? 2 : 1;
            Require(targeting[audience] > targeting[otherAudience], name + " is aimed at its intended audience");
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
            return features.Sum(feature => feature.DevTime);
        }
    }
}
