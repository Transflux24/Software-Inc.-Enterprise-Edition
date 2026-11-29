using System;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string LocalCoop = "Local co-op";
        private const string Careers = "Multi-season careers";
        private const string PlayerDevelopment = "Player development";
        private const uint SportsTestStock = 100000;
        private const float SequelPriceMultiplier = 1.20f;
        private const float FollowUpLaunchAwareness = 0.2f;

        private static readonly string[] ConsoleOriginals = { "Pilot Console Arcade", "Pilot Console Sim" };
        private static readonly string[] ConsoleFollowUps = { "Pilot Console Arcade II", "Pilot Console Sim II" };
        private static readonly string[][] SequelAdditions =
        {
            new[] { LocalCoop, "Custom cups" },
            new[] { Careers, PlayerDevelopment }
        };

        private static void RunSportsSequelMarket(MarketSimulation market, SoftwareProduct console, bool originalsOnly,
            bool standalone, bool reload)
        {
            Company company = GameSettings.Instance.MyCompany;
            SoftwareType sportsType = market.SoftwareTypes[GameType];
            Require(SequelAdditions.SelectMany(choices => choices).All(sportsType.Features.ContainsKey),
                "the live Sports catalog includes all sequel features");
            var originals = ConsoleOriginals.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            Require(HasFeature(console, SecondController) && HasFeature(console, SaveStorage),
                "the sequel market uses the full two-port console with persistent saves");
            foreach (SoftwareProduct original in originals) VerifySequelMarketProduct(original, console);

            if (!reload)
            {
                Require(originals.All(original => !original.HasSequel && original.UnitSum > 0),
                    "the source save contains two already-selling originals before their sequels");
                LogSequelBaseline(console, originals);

                foreach (SoftwareProduct original in originals)
                    original.ChangePhysicalCopiesDirectly(SportsTestStock);

                if (!originalsOnly)
                {
                    SeedSportsRandom(market, 1980);
                    LaunchSportsFollowUps(market, originals, console, standalone);
                }

                // Use the same market random streams and sale dates after development in both branches.
                SeedSportsRandom(market, 1981);
                SDateTime date = SDateTime.Now();
                for (int month = 0; month < 6; month++)
                {
                    date += new SDateTime(0, 1, 0);
                    SimulateMarketMonth(market, date);
                }
            }

            for (int index = 0; index < originals.Length; index++)
            {
                SoftwareProduct original = originals[index];
                VerifySequelMarketProduct(original, console);
                LogSequelResult(original);
                if (originalsOnly)
                {
                    Require(!original.HasSequel && !company.Products.Any(product => product.Name == ConsoleFollowUps[index]),
                        "the control retains " + original.Name + " without releasing a sequel");
                    continue;
                }

                SoftwareProduct release = company.Products.Single(product => product.Name == ConsoleFollowUps[index]);
                VerifySequelMarketProduct(release, console);
                Require(standalone ? release.SequelTo == null && !original.HasSequel :
                    release.SequelTo == original && original.Sequel == release,
                    release.Name + " has the expected native lineage");
                Require(release.Price > original.Price && original.Features.All(feature => HasFeature(release, feature.Name)) &&
                    SequelAdditions[index].All(feature => HasFeature(release, feature)),
                    release.Name + " retains the original design and both new features at a higher price");
                LogSequelResult(release);
            }
        }

        private static void LaunchSportsFollowUps(MarketSimulation market, SoftwareProduct[] originals, SoftwareProduct console,
            bool standalone)
        {
            float arcadeBudget = QueueSportsFollowUp(originals[0], console, ConsoleFollowUps[0], ArcadeBuild, SequelAdditions[0], standalone);
            float simBudget = QueueSportsFollowUp(originals[1], console, ConsoleFollowUps[1], SimBuild, SequelAdditions[1], standalone);
            Require(Math.Abs(arcadeBudget - simBudget) < 0.01f,
                "both follow-ups add the same nominal feature development time");

            Company company = GameSettings.Instance.MyCompany;
            Actor founder = GameSettings.Instance.sActorManager.Actors.First(actor => actor.employee.Founder);
            founder.UsingPoint = GetSportsWorkstation();
            try
            {
                for (int index = 0; index < ConsoleFollowUps.Length; index++)
                {
                    // Match the work and launch random streams despite differences in how the design window opens.
                    SeedSportsRandom(market, 2000 + 10 * index);
                    string name = ConsoleFollowUps[index];
                    DesignDocument design = company.WorkItems.OfType<DesignDocument>().Single(project => project.SoftwareName == name);
                    CompleteProject(design, founder);
                    SoftwareProduct release = company.Products.Single(product => product.Name == name);
                    Require(release.UnitSum == 0, release.Name + " is a new, unsold release");
                    release.ChangePhysicalCopiesDirectly(SportsTestStock);
                    release.SetAwareness(FollowUpLaunchAwareness, fromNetwork: false);
                    LogFollowUpLaunch(release, console);
                }
            }
            finally
            {
                GameSettings.GameSpeed = 0;
                founder.UsingPoint = null;
            }
        }

        private static InteractionPoint GetSportsWorkstation()
        {
            Furniture pcPrefab = ObjectDatabase.Instance.GetFurniture("Old Computer").GetComponent<Furniture>();
            return GameSettings.Instance.sRoomManager.Rooms
                .SelectMany(room => room.GetFurniture(pcPrefab.Type))
                .SelectMany(computer => computer.InteractionPoints)
                .FirstOrDefault(point => point.MainAction) ?? BuildTestWorkstation(out _);
        }

        private static float QueueSportsFollowUp(SoftwareProduct original, SoftwareProduct console, string name,
            string[] previousChoices, string[] additions, bool standalone)
        {
            DesignDocumentWindow design = HUD.Instance.docWindow;
            if (standalone) design.ShowWith(GameType, Sports);
            else design.ShowSequel(original);
            Require(design.SequelTo == (standalone ? null : original) && design.GetCategory().Name == Sports,
                "the game opened a Sports design with the expected predecessor");
            if (design.CurrentPage == 0) design.ChangePage(1);
            ClearSportsTargets(design);
            var choices = previousChoices.Concat(additions).ToArray();
            var available = design.FeatureCards.SelectMany(card => card.SubFeatures.Keys).Select(feature => feature.Name).ToArray();
            var missing = choices.Except(available).ToArray();
            Require(missing.Length == 0, "the native Sports design lists " + string.Join(", ", missing) +
                " (available: " + string.Join(", ", available) + ")");
            SelectOnlyFeatures(design, choices);
            SelectSportsTarget(design, console);

            var features = design.GetFeatures();
            Require(features.OfType<SubFeature>().Count() == previousChoices.Length + additions.Length &&
                choices.All(nameToFind => features.Any(feature => feature.Name == nameToFind)),
                "the design retained the three original choices and selected both new choices");
            design.ProductName.text = name;
            float price = Mathf.Round(original.Price * SequelPriceMultiplier * 100f) / 100f;
            design.PriceText.text = price.CurrencyMul().ToString("F2", CultureInfo.CurrentCulture);
            design.PriceEndEdit();
            Require(Math.Abs(design.Price - price) < 0.01f, "the new game is priced at the staged premium");
            design.SubmarketSlider.ApplyRatio((float)original.Submarkets[0], (float)original.Submarkets[1], (float)original.Submarkets[2]);
            design.DevelopNow(null, instaDevelop: false);
            return features.Where(feature => additions.Contains(feature.Name)).Sum(feature => feature.DevTime);
        }

        private static void LogFollowUpLaunch(SoftwareProduct release, SoftwareProduct console)
        {
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "MATCHED LAUNCH {0} consoleId={1} date={2}-{3}-{4} price={5:F2} awareness={6:F3} stock={7} features={8} tech={9} targeting={10}",
                release.Name, console.ID, release.Release.RealYear, release.Release.Month, release.Release.Day,
                release.Price, release.GetRealAwareness(), release.PhysicalCopies,
                string.Join(",", release.Features.Select(feature => feature.Name).OrderBy(name => name, StringComparer.Ordinal)),
                string.Join(",", release.TechLevels.OrderBy(tech => tech.Key, StringComparer.Ordinal).Select(tech => tech.Key + "=" + tech.Value.Year)),
                string.Join(",", release.Submarkets.Select(value => value.ToString("F5", CultureInfo.InvariantCulture)))));
        }

        private static void VerifySequelMarketProduct(SoftwareProduct product, SoftwareProduct console)
        {
            Require(product.Type.Name == GameType && product.Category.Name == Sports &&
                product.GetOSs().SequenceEqual(new[] { console }) && !product.Archived && !product.PlayerArchived &&
                product.Price > 0, product.Name + " remains on sale for the full console");
        }

        private static void LogSequelBaseline(SoftwareProduct console, SoftwareProduct[] originals)
        {
            SDateTime date = SDateTime.Now();
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "SEQUEL BASELINE year={0} month={1} day={2} consoleId={3} users={4} arcadeUnits={5} simUnits={6} arcadeCash={7:F2} simCash={8:F2}",
                date.RealYear, date.Month, date.Day, console.ID, console.Userbase, originals[0].UnitSum,
                originals[1].UnitSum, SportsProductCash(originals[0]), SportsProductCash(originals[1])));
        }

        private static void LogSequelResult(SoftwareProduct product)
        {
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "RESULT {0} price={1:F2} devTime={2:F2} units={3} cash={4:F2} active={5} stock={6} predecessorId={7} sequelBonus={8:F3}",
                product.Name, product.Price, product.DevTime, product.UnitSum, SportsProductCash(product),
                product.Userbase, product.PhysicalCopies, product.SequelTo?.ID ?? 0, product.SequelBonus));
        }

        private static double SportsProductCash(SoftwareProduct product)
        {
            return product.GetCashflow(license: false).Sum(value => (double)value);
        }
    }
}
