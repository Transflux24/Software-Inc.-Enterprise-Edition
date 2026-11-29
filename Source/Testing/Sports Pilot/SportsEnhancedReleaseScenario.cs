using System;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string AnimatedMatch = "Animated players and crowds";
        private const string EnhancedArcadeName = "Pilot Enhanced Arcade";
        private const float EnhancedLaunchAwareness = 0.2f;

        private static void RunEnhancedSportsMarket(MarketSimulation market, SoftwareProduct early, SoftwareProduct next,
            bool portArcade, bool matchAwareness, bool reload)
        {
            VerifySportsPortConsoles(early, next);
            Company company = GameSettings.Instance.MyCompany;
            var games = ConsoleOriginals.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            SoftwareProduct arcade = games[0];
            if (!reload)
            {
                foreach (SoftwareProduct game in games) VerifyPortMarketGame(game, early, next, ported: false);
                var rivals = FindSportsRivals(market).Where(product => product.HasOS(next)).OrderBy(product => product.ID).ToArray();
                Require(rivals.Length == EstablishedSportsRivalCount && rivals.All(rival => rival.Userbase > 0 && rival.UnitSum > 0),
                    "the same two established Sports rivals are already on the enhanced console");
                Require(!company.Products.Any(product => product.Name == EnhancedArcadeName),
                    "the baseline precedes the new Sports release");
                LogPortBaseline(early, next, games, rivals);

                foreach (SoftwareProduct game in games)
                    game.ChangePhysicalCopiesDirectly(PortTestStock);
                float originalAwareness = arcade.GetRealAwareness();
                SoftwareProduct launch = arcade;
                if (portArcade)
                    CompleteSportsPorts(market, company, new[] { arcade }, next);
                else
                {
                    float awareness = matchAwareness ? originalAwareness : EnhancedLaunchAwareness;
                    launch = LaunchEnhancedArcade(market, company, arcade, early, next, awareness);
                    games = games.Concat(new[] { launch }).ToArray();
                }
                Require(!matchAwareness || launch.GetRealAwareness() == originalAwareness,
                    "the arcade option starts at the original's saved awareness");
                LogEnhancedLaunch(launch);
                SimulateSportsPortMonths(market, games, games.Select(game => game.Price).ToArray());
                foreach (SoftwareProduct rival in rivals)
                    Debug.Log(SportsLog + "RIVAL END id=" + rival.ID + " units=" + rival.UnitSum +
                        " active=" + rival.Userbase + " stillOnConsole=" + rival.HasOS(next));
            }

            VerifyPortMarketGame(arcade, early, next, portArcade);
            VerifyPortMarketGame(games[1], early, next, ported: false);
            LogSportsPortResult(arcade, early, next);
            LogSportsPortResult(games[1], early, next);

            if (portArcade)
            {
                Require(!company.Products.Any(product => product.Name == EnhancedArcadeName),
                    "the port branch adds platform support to the existing arcade release");
                return;
            }

            var newGame = company.Products.Single(product => product.Name == EnhancedArcadeName);
            string[] originalChoices = arcade.Features.Select(feature => feature.Name).ToArray();
            Require(newGame.Type.Name == GameType && newGame.Category.Name == Sports && newGame.SequelTo == null &&
                newGame.Features.Select(feature => feature.Name).ToHashSet().SetEquals(originalChoices.Concat(new[] { AnimatedMatch })) &&
                newGame.GetOSs().SequenceEqual(new[] { next }) && newGame.Price == arcade.Price &&
                !newGame.Archived && !newGame.PlayerArchived &&
                SoftwareType.OSDependenciesMet(next, newGame.Features) && !SoftwareType.OSDependenciesMet(early, newGame.Features),
                "the new standalone arcade game adds one feature, costs the same, and requires the enhanced console");
            LogSportsPortResult(newGame, early, next);
        }

        private static SoftwareProduct LaunchEnhancedArcade(MarketSimulation market, Company company,
            SoftwareProduct arcade, SoftwareProduct early, SoftwareProduct next, float awareness)
        {
            SeedSportsRandom(market, 1980);
            DesignDocumentWindow design = HUD.Instance.docWindow;
            var featureChoices = arcade.Features.OfType<SubFeature>().Select(feature => feature.Name)
                .Concat(new[] { AnimatedMatch }).ToArray();
            OpenSportsDesign(design, featureChoices);
            SelectSportsTarget(design, next, excludedTarget: early);
            Require(design.SequelTo == null, "the enhanced game is a new arcade IP");
            design.ProductName.text = EnhancedArcadeName;
            design.PriceText.text = arcade.Price.CurrencyMul().ToString("F2", CultureInfo.CurrentCulture);
            design.PriceEndEdit();
            Require(design.Price == arcade.Price, "the new design matches the original game's retail price");
            design.SubmarketSlider.ApplyRatio((float)arcade.Submarkets[0], (float)arcade.Submarkets[1], (float)arcade.Submarkets[2]);
            design.DevelopNow(null, instaDevelop: false);

            var project = company.WorkItems.OfType<DesignDocument>().Single(item => item.SoftwareName == EnhancedArcadeName);
            Actor founder = GameSettings.Instance.sActorManager.Actors.First(actor => actor.employee.Founder);
            founder.UsingPoint = GetSportsWorkstation();
            try { CompleteProject(project, founder); }
            finally
            {
                GameSettings.GameSpeed = 0;
                founder.UsingPoint = null;
            }

            var release = company.Products.Single(product => product.Name == EnhancedArcadeName);
            release.ChangePhysicalCopiesDirectly(PortTestStock);
            release.SetAwareness(awareness, fromNetwork: false);
            return release;
        }

        private static void LogEnhancedLaunch(SoftwareProduct game)
        {
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "ARCADE-OPTION {0} price={1:F2} stock={2} awareness={3:R} consoleIds={4}",
                game.Name, game.Price, game.PhysicalCopies, game.GetRealAwareness(),
                string.Join(",", game.GetOSs().Select(platform => platform.ID))));
        }
    }
}
