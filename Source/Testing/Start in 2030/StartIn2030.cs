using System.Collections.Generic;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed class StartIn2030Mod : ModMeta
    {
        public override string Name { get { return "Start in 2030 (Testing)"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class StartIn2030 : ModBehaviour
    {
        private const int TestYear = 2030;
        private bool addedYear;

        public override void OnActivate()
        {
            var years = new List<int>(ActorCustomization.StartYears);
            if (years.Contains(TestYear))
            {
                return;
            }

            int index = years.FindIndex(year => year > TestYear);
            years.Insert(index < 0 ? years.Count : index, TestYear);
            addedYear = true;
            UpdateYears(years);
        }

        public override void OnDeactivate()
        {
            if (!addedYear)
            {
                return;
            }

            var years = new List<int>(ActorCustomization.StartYears);
            years.Remove(TestYear);
            addedYear = false;
            UpdateYears(years);
        }

        private static void UpdateYears(List<int> years)
        {
            ActorCustomization.StartYears = years.ToArray();
            ActorCustomization customization = ActorCustomization.Instance;
            if (customization != null && customization.Year != null)
            {
                customization.Year.UpdateContent(ActorCustomization.StartYears);
            }
        }
    }
}
