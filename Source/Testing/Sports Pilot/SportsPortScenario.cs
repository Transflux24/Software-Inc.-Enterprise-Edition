using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Tyd;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string EnhancedGraphics = "Enhanced 2D graphics";
        private const string EnhancedChipset = "Enhanced 2D chipset";
        private const string NextConsoleName = "Pilot Enhanced 2D Console";
        private const uint PortTestStock = 250000;
        private const int EstablishedSportsRivalCount = 2;

        private static void ConfigurePortConsoleCatalog(string fixturePath, SoftwareType os, SoftwareCategory console, TydTable recipe)
        {
            if (!os.Features.ContainsKey(EnhancedGraphics))
                AddPilotFeatures(fixturePath, "Enhanced Console", os, appendToSave: true);
            if (console.Manufacturing.Components.Any(component => component.Name == EnhancedChipset)) return;

            // The archived save includes the earlier recipe. Replace it on the existing category used by the releases.
            var field = typeof(SoftwareCategory).GetField(nameof(SoftwareCategory.Manufacturing));
            Require(field != null, "the game exposes the console manufacturing recipe");
            field.SetValue(console, new Manufacturing(recipe, os, console, fixturePath));
        }

        private static SoftwareProduct StageNextConsole(MarketSimulation market, SoftwareProduct early)
        {
            SDateTime date = SDateTime.Now();
            var features = early.Features.Concat(new[] { early.Type.Features[EnhancedGraphics] }).ToArray();
            byte[] appearance = HardwareDesignInstance.GenerateRandomDesign(early.Category.Manufacturing, null, null, null, features, null);
            // Use a separate platform ID. The old console remains a target in its own right.
            var console = new SoftwareProduct(NextConsoleName, early.Type, early.Category, null,
                early.CodeProgress, early.ArtProgress, early.CodeQuality, early.ArtQuality, early.Quality.ToArray(),
                early.CreativityScore, early.Price, false, early.Submarkets.ToArray(), date, date, early.Bugss, false,
                early.DevCompany, null, market.GetID(), 0.0, features, new Dictionary<string, TechLevel>(early.TechLevels),
                null, 0u, null, 0, new Dictionary<SoftwareProduct, float>(), hardwareDesign: appearance);
            console.Userbase = early.Userbase;
            early.DevCompany.Products.Add(console);
            market.AddProduct(console, mock: false);
            return console;
        }

        private static IEnumerable<SoftwareProduct> FindSportsRivals(MarketSimulation market)
        {
            return market.GetAllProducts(archived: false).Where(product =>
                product.Type.Name == GameType && product.Category.Name == Sports && !product.DevCompany.Player);
        }

        private static void StageSportsRivals(MarketSimulation market, SoftwareProduct next)
        {
            var candidates = FindSportsRivals(market).ToArray();
            Require(candidates.All(product => !product.HasOS(next)), "the source save has an empty enhanced-console Sports catalog");
            SDateTime date = SDateTime.Now();
            var rivals = candidates.Where(product =>
                    product.Release < date && product.Price > 0 && !product.InHouse && !product.DevCompany.Bankrupt &&
                    product.Userbase > 0 && product.UnitSum > 0 && SoftwareType.OSDependenciesMet(next, product.Features))
                .OrderByDescending(product => product.Userbase).ThenBy(product => product.ID)
                .Take(EstablishedSportsRivalCount).ToArray();
            Require(rivals.Length == EstablishedSportsRivalCount,
                "the source market has two established, compatible paid Sports games (found " + rivals.Length + ")");
            foreach (SoftwareProduct rival in rivals)
            {
                rival.AddOS(next);
                market.RegisterOSSupport(rival.Category, next);
            }
        }

        private static void VerifySportsPortConsoles(SoftwareProduct early, SoftwareProduct next)
        {
            Require(next.Category == early.Category && next.ID != early.ID && next.SequelTo == null &&
                HasFeature(next, EnhancedGraphics) && HasFeature(next, SecondController) && HasFeature(next, SaveStorage) &&
                next.TechLevels.ContainsKey("2D") && !HasFeature(early, EnhancedGraphics),
                "the model is a separate enhanced-2D home console with two ports and persistent saves");
            Manufacturing recipe = next.Category.Manufacturing;
            HardwareComponent chipset = recipe.Components.Single(part => part.Name == EnhancedChipset);
            recipe.GetProcessInfo(early.Features, null, out float earlyCost, out _, out int earlyInputs);
            recipe.GetProcessInfo(next.Features, null, out float nextCost, out _, out int nextInputs);
            Require(Math.Abs(nextCost - earlyCost - chipset.Price) < 0.01f &&
                (earlyInputs & chipset.Mask) == 0 && (nextInputs & chipset.Mask) != 0,
                "the new console adds the enhanced graphics part to the native bill of materials");
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "BOM {0} printedCost={1:F2} chipset={2:F2}", next.Name, nextCost, chipset.Price));
        }

        private static void RunSportsPortMarket(MarketSimulation market, SoftwareProduct early, SoftwareProduct next,
            bool portGames, bool establishedRivals, bool createBaseline, bool reload)
        {
            VerifySportsPortConsoles(early, next);

            Company company = GameSettings.Instance.MyCompany;
            var games = ConsoleOriginals.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            if (!reload)
            {
                Require(next.Userbase == early.Userbase && early.Userbase > 0,
                    "both consoles begin with the same seeded active audience");
                foreach (SoftwareProduct game in games)
                {
                    VerifyPortMarketGame(game, early, next, ported: false);
                    Require(SoftwareType.OSDependenciesMet(next, game.Features),
                        next.Name + " satisfies " + game.Name + " in the native compatibility check");
                }
                var rivals = FindSportsRivals(market).Where(product => product.HasOS(next)).OrderBy(product => product.ID).ToArray();
                Require(rivals.Length == (establishedRivals ? EstablishedSportsRivalCount : 0) &&
                    rivals.All(rival => rival.Userbase > 0 && rival.UnitSum > 0),
                    "the enhanced console starts with the expected established Sports catalog");
                LogPortBaseline(early, next, games, rivals);
                if (createBaseline) return;

                var prices = games.Select(game => game.Price).ToArray();
                foreach (SoftwareProduct game in games)
                    game.ChangePhysicalCopiesDirectly(PortTestStock);
                if (portGames) CompleteSportsPorts(market, company, games, next);

                SimulateSportsPortMonths(market, games, prices);
                foreach (SoftwareProduct rival in rivals)
                    Debug.Log(SportsLog + "RIVAL END id=" + rival.ID + " units=" + rival.UnitSum +
                        " active=" + rival.Userbase + " stillOnConsole=" + rival.HasOS(next));
            }

            foreach (SoftwareProduct game in games)
            {
                VerifyPortMarketGame(game, early, next, portGames);
                LogSportsPortResult(game, early, next);
            }
        }

        private static void SimulateSportsPortMonths(MarketSimulation market, SoftwareProduct[] games, float[] prices)
        {
            SeedSportsRandom(market, 1981);
            SDateTime date = SDateTime.Now();
            for (int month = 0; month < 6; month++)
            {
                date += new SDateTime(0, 1, 0);
                SimulateMarketMonth(market, date);
                Require(games.All(game => game.PhysicalCopies > 0 && game.MissedPhysicalSales == 0),
                    "all tracked games stayed in stock throughout the six-month sales test");
            }
            Require(games.Select(game => game.Price).SequenceEqual(prices),
                "all tracked Sports releases kept their starting prices");
        }

        private static void LogSportsPortResult(SoftwareProduct game, SoftwareProduct early, SoftwareProduct next)
        {
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "RESULT {0} productId={1} price={2:F2} units={3} cash={4:F2} active={5} stock={6} reach={7} earlyUsers={8} nextUsers={9} consoleIds={10}",
                game.Name, game.ID, game.Price, game.UnitSum, SportsProductCash(game), game.Userbase, game.PhysicalCopies,
                game.GetReach(), early.Userbase, next.Userbase, string.Join(",", game.GetOSs().Select(target => target.ID))));
        }

        private static void CompleteSportsPorts(MarketSimulation market, Company company, SoftwareProduct[] games, SoftwareProduct next)
        {
            Actor founder = GameSettings.Instance.sActorManager.Actors.First(actor => actor.employee.Founder);
            founder.UsingPoint = GetSportsWorkstation();
            try
            {
                SeedSportsRandom(market, 1980);
                foreach (SoftwareProduct game in games)
                {
                    ProductWindow.StartPort(game);
                    HUD.Instance.TeamSelectWindow.SelectAllNone(true);
                    HUD.Instance.TeamSelectWindow.Accept();
                    ProductWindow picker = HUD.Instance.GetProductWindow("Port");
                    Require(picker.ProductList.ActualItems.Contains(next),
                        "the native port picker offers " + next.Name + " for " + game.Name);
                    picker.ProductList.Select(next, keepInView: false);
                    Require(picker.ProductList.GetSelected<SoftwareProduct>().SequenceEqual(new[] { next }),
                        "the native port picker selected only the new console");
                    picker.PressOK();

                    SoftwarePort job = company.WorkItems.OfType<SoftwarePort>().Single(work => work.Product == game);
                    SoftwarePort.PortProgress target = job.OSs.Single();
                    Require(target.Product == next && !game.HasOS(next), "the port job is queued for the new console");
                    ResumeWorkClock();
                    int steps = 0;
                    const float workDelta = 30f;
                    while (!target.Ported && steps < 2000)
                    {
                        job.DoWork(founder, 1f, workDelta, secondary: false);
                        steps++;
                    }
                    Require(target.Finished && target.Ported && game.HasOS(next),
                        "normal porting work completed and shipped support for " + game.Name);
                    Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                        "PORTING {0} steps={1} workDelta={2:F0} goal={3:F2} consoleId={4}",
                        game.Name, steps, workDelta, target.Goal, next.ID));
                }
            }
            finally
            {
                GameSettings.GameSpeed = 0;
                founder.UsingPoint = null;
            }
        }

        private static void VerifyPortMarketGame(SoftwareProduct game, SoftwareProduct early, SoftwareProduct next, bool ported)
        {
            Require(game.Type.Name == GameType && game.Category.Name == Sports && game.Price > 0 &&
                !game.Archived && !game.PlayerArchived && game.HasOS(early),
                game.Name + " remains on sale for the early console");
            Require(game.GetOSs().Count() == (ported ? 2 : 1) && game.HasOS(next) == ported &&
                game.MarketEvents.Any(entry => entry.Type == MarketEvent.EventType.Port) == ported,
                game.Name + " has the expected platform targets and native port event");
        }

        private static void LogPortBaseline(SoftwareProduct early, SoftwareProduct next, SoftwareProduct[] games, SoftwareProduct[] rivals)
        {
            SDateTime date = SDateTime.Now();
            Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                "PORT-BASELINE year={0} month={1} day={2} earlyId={3} nextId={4} earlyUsers={5} nextUsers={6} arcadeId={7} simId={8} arcadeUnits={9} simUnits={10} arcadeCash={11:F2} simCash={12:F2} nextSportsRivals={13} rivals={14} arcadePrice={15:F2} simPrice={16:F2} stockEach={17}",
                date.RealYear, date.Month, date.Day, early.ID, next.ID, early.Userbase, next.Userbase, games[0].ID, games[1].ID,
                games[0].UnitSum, games[1].UnitSum, SportsProductCash(games[0]), SportsProductCash(games[1]), rivals.Length,
                string.Join(",", rivals.Select(rival => rival.ID)), games[0].Price, games[1].Price, PortTestStock));
            foreach (SoftwareProduct rival in rivals)
                Debug.Log(SportsLog + string.Format(CultureInfo.InvariantCulture,
                    "RIVAL START {0} by {1} id={2} release={3}-{4} units={5} active={6} price={7:F2} stock={8}",
                    rival.Name, rival.DevCompany.Name, rival.ID, rival.Release.RealYear, rival.Release.Month + 1,
                    rival.UnitSum, rival.Userbase, rival.Price, rival.PhysicalCopies));
        }
    }
}
