using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Tyd;
using UnityEngine;

namespace EnterpriseEdition.Editor2D
{
    public sealed class Editor2DMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition 2D Editor"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class EditorFeatures : ModBehaviour
    {
        private const string EditorType = "2D Editor";
        private readonly List<SubFeature> addedFeatures = new List<SubFeature>();
        private SoftwareType editor;

        public override void OnActivate()
        {
            if (editor != null) return;

            GameData.InitializeNow();
            SoftwareType target = GameData.GetSoftwareType(EditorType);
            SpecFeature graphics = target.Features.Values.OfType<SpecFeature>().SingleOrDefault(group => group.Spec == "2D");
            if (target.Modded || graphics == null)
            {
                Debug.LogWarning("Enterprise Edition 2D Editor needs the base 2D Editor feature group.");
                return;
            }

            SubFeature[] features =
            {
                Feature(graphics, "Palette editing", "Save an image palette and remap the pixels that use its colors.", 4, 0.85, 6, 1, 1),
                Feature(graphics, "Tile preview", "Preview a tile repeated on a grid and check its edges for seams.", 4, 0.85, 6, 1, 0),
                Feature(graphics, "Sprite-sheet export", "Arrange sprites in a single image for a game or another graphics tool.", 5, 1, 6, 2, 0),
                Feature(graphics, "Alignment guides", "Snap artwork to guides, page edges, and nearby objects.", 4, 0.85, 1, 6, 1),
                Feature(graphics, "Reusable symbols", "Place repeated symbols and update their instances from a shared original.", 4, 0.85, 2, 6, 0),
                Feature(graphics, "Print area and scale", "Set what will print and preview the image at its final size.", 5, 1, 0, 6, 0),
                Feature(graphics, "Selection transforms", "Move, resize, or rotate a selected part of an image.", 4, 0.9, 2, 2, 2)
            };
            if (features.Any(feature => target.Features.ContainsKey(feature.Name)))
            {
                Debug.LogWarning("Enterprise Edition 2D Editor found a conflicting feature name.");
                return;
            }

            foreach (SubFeature feature in features)
            {
                target.Features.Add(feature.Name, feature);
                addedFeatures.Add(feature);
            }
            editor = target;
        }

        public override void OnDeactivate()
        {
            if (editor == null) return;

            foreach (SubFeature feature in addedFeatures)
            {
                FeatureBase current;
                if (editor.Features.TryGetValue(feature.Name, out current) && ReferenceEquals(current, feature))
                    editor.Features.Remove(feature.Name);
            }
            addedFeatures.Clear();
            editor = null;
        }

        private static SubFeature Feature(SpecFeature parent, string name, string description, int devTime,
            double codeArt, int drawing, int design, int retouching)
        {
            string definition = string.Format(CultureInfo.InvariantCulture,
                "Feature\n{{\nName \"{0}\"\nDescription \"{1}\"\nLevel 1\nDevTime {2}\nCodeArt {3}\nSubmarkets [ {4}; {5}; {6} ]\n}}",
                name, description, devTime, codeArt, drawing, design, retouching);
            return new SubFeature((TydCollection)TydFromText.ParseOne(definition), parent, EditorType, null);
        }
    }
}
