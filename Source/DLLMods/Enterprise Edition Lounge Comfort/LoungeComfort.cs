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
        private sealed class ComfortBinding
        {
            public readonly string StockId;
            public readonly string LoungeId;
            public Furniture Prefab;
            public float LoadedComfort;

            public ComfortBinding(string stockId, string loungeId)
            {
                StockId = stockId;
                LoungeId = loungeId;
            }
        }

        private readonly ComfortBinding[] bindings =
        {
            new ComfortBinding("LeatherCouch", "EE_LoungeLeatherCouch"),
            new ComfortBinding("ModernCouch", "EE_LoungeModernCouch")
        };

        public override void OnActivate()
        {
            GameSettings.GameReady += OnGameReady;
            SynchronizeComfort(true);
        }

        public override void OnDeactivate()
        {
            GameSettings.GameReady -= OnGameReady;
            foreach (var binding in bindings)
            {
                if (binding.Prefab != null)
                {
                    binding.Prefab.Comfort = binding.LoadedComfort;
                    SetPlacedComfort(binding.LoungeId, binding.LoadedComfort);
                }
                binding.Prefab = null;
            }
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

            foreach (var binding in bindings)
            {
                var couch = database.GetFurnitureComponent(binding.LoungeId);
                if (couch == null)
                    continue;

                bool replaced = couch != binding.Prefab;
                if (replaced)
                {
                    var stock = database.GetFurnitureComponent(binding.StockId);
                    if (stock == null)
                        continue;

                    // The TyD loader clamps inherited comfort to 1.0. Read the built-in tier after loading.
                    binding.LoadedComfort = couch.Comfort;
                    couch.Comfort = stock.Comfort;
                    binding.Prefab = couch;
                }
                if (includePlaced || replaced)
                    SetPlacedComfort(binding.LoungeId, couch.Comfort);
            }
        }

        private static void SetPlacedComfort(string loungeId, float comfort)
        {
            var game = GameSettings.Instance;
            if (game == null || game.sRoomManager == null)
                return;

            foreach (Furniture item in game.sRoomManager.AllFurniture)
            {
                if (item != null && item.name == loungeId)
                    item.Comfort = comfort;
            }
        }
    }
}
