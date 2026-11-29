using System;
using UnityEngine;

namespace EnterpriseEdition.Lounges
{
    public sealed class LoungeComfortMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Lounge Comfort"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class LoungeComfortBehaviour : ModBehaviour
    {
        private const string StockId = "LeatherCouch";
        private const string LoungeId = "EE_LoungeLeatherCouch";
        private Furniture boundPrefab;
        private float loadedComfort;

        public override void OnActivate()
        {
            GameSettings.GameReady += OnGameReady;
            SynchronizeComfort(true);
        }

        public override void OnDeactivate()
        {
            GameSettings.GameReady -= OnGameReady;
            if (boundPrefab != null)
            {
                boundPrefab.Comfort = loadedComfort;
                SetPlacedComfort(loadedComfort);
            }
            boundPrefab = null;
        }

        private void Update()
        {
            // Loading or reloading furniture can replace the prefab after mod activation.
            SynchronizeComfort(false);
        }

        private void OnGameReady(object sender, EventArgs args)
        {
            SynchronizeComfort(true);
        }

        private void SynchronizeComfort(bool includePlaced)
        {
            var database = ObjectDatabase.Instance;
            if (database == null)
                return;

            var couch = database.GetFurnitureComponent(LoungeId);
            if (couch == null)
                return;

            if (couch != boundPrefab)
            {
                var stock = database.GetFurnitureComponent(StockId);
                if (stock == null)
                    return;

                // The TyD loader clamps inherited comfort to 1.0. Read the built-in tier after loading.
                loadedComfort = couch.Comfort;
                couch.Comfort = stock.Comfort;
                boundPrefab = couch;
                includePlaced = true;
            }
            if (includePlaced)
                SetPlacedComfort(couch.Comfort);
        }

        private static void SetPlacedComfort(float comfort)
        {
            var game = GameSettings.Instance;
            if (game == null || game.sRoomManager == null)
                return;

            foreach (Furniture item in game.sRoomManager.AllFurniture)
            {
                if (item != null && item.name == LoungeId)
                    item.Comfort = comfort;
            }
        }
    }
}
