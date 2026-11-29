using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Tyd;
using UnityEngine;

namespace EnterpriseEdition.OfficeSoftware
{
    public sealed class OfficeSoftwareMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Office Software"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class OfficeSoftwareFeatures : ModBehaviour
    {
        private const string OfficeTypeName = "Office Software";
        private SoftwareType office;
        private readonly List<SubFeature> addedFeatures = new List<SubFeature>();

        public override void OnActivate()
        {
            if (office != null) return;

            GameData.InitializeNow();
            SoftwareType target = GameData.GetSoftwareType(OfficeTypeName);
            SpecFeature system = FindGroup(target, "System");
            SpecFeature interfaceGroup = FindGroup(target, "2D");
            if (target.Modded || system == null || interfaceGroup == null)
            {
                Debug.LogWarning("Enterprise Edition Office Software needs the base Office Software feature groups.");
                return;
            }

            // Extending the installed definition keeps the stock feature order, scripts, and add-on references.
            SubFeature[] features =
            {
                Feature(interfaceGroup, "Paragraph styles", "Keep headings and body text consistent across long documents.", 1, 3, 0.8, 0, 5, 0, 0),
                Feature(system, "Mail merge", "Create personalized letters and labels from a list of contacts.", 1, 4, 1, 0, 5, 0, 0),
                Feature(system, "Track changes", "Show edits and let readers accept or reject them in a shared draft.", 2, 6, 0.9, 1990, 6, 0, 0),
                Feature(system, "Formula references", "Build calculations that update when cells elsewhere in the sheet change.", 1, 4, 1, 0, 0, 5, 0),
                Feature(system, "Sort and filter", "Order rows and narrow a table to the records a user needs.", 1, 3, 0.9, 0, 0, 5, 0),
                Feature(system, "Pivot tables", "Summarize large tables by grouping rows and calculating totals.", 2, 7, 0.9, 1990, 0, 7, 0),
                Feature(interfaceGroup, "Slide masters", "Apply shared formatting and layouts across a presentation.", 1, 4, 0.6, 0, 0, 0, 5),
                Feature(interfaceGroup, "Speaker notes", "Keep private cues attached to each slide.", 1, 3, 0.8, 0, 0, 0, 5),
                Feature(interfaceGroup, "Presenter view", "Show the current slide, next slide, and notes on a private display.", 2, 6, 0.7, 1995, 0, 0, 7)
            };
            if (features.Any(feature => target.Features.ContainsKey(feature.Name)))
            {
                Debug.LogWarning("Enterprise Edition Office Software found a conflicting Office feature name.");
                return;
            }

            foreach (SubFeature feature in features)
            {
                target.Features.Add(feature.Name, feature);
                addedFeatures.Add(feature);
            }
            office = target;
        }

        public override void OnDeactivate()
        {
            if (office == null) return;
            foreach (SubFeature feature in addedFeatures)
            {
                FeatureBase current;
                if (office.Features.TryGetValue(feature.Name, out current) && ReferenceEquals(current, feature))
                    office.Features.Remove(feature.Name);
            }
            addedFeatures.Clear();
            office = null;
        }

        private static SpecFeature FindGroup(SoftwareType type, string specialization)
        {
            return type.Features.Values.OfType<SpecFeature>().SingleOrDefault(group => group.Spec == specialization);
        }

        private static SubFeature Feature(SpecFeature parent, string name, string description, int level,
            int devTime, double codeArt, int unlock, int documents, int spreadsheets, int presentations)
        {
            string technology = unlock == 0 ? string.Empty : string.Format(CultureInfo.InvariantCulture, "Unlock {0}\n", unlock);
            string definition = string.Format(CultureInfo.InvariantCulture,
                "Feature\n{{\nName \"{0}\"\nDescription \"{1}\"\nLevel {2}\nDevTime {3}\nCodeArt {4}\n{5}Submarkets [ {6}; {7}; {8} ]\n}}",
                name, description, level, devTime, codeArt, technology, documents, spreadsheets, presentations);
            return new SubFeature((TydCollection)TydFromText.ParseOne(definition), parent, OfficeTypeName, null);
        }
    }
}
