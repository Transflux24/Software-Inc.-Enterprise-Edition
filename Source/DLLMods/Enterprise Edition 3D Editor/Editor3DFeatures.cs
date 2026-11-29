using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Tyd;
using UnityEngine;

namespace EnterpriseEdition.Editor3D
{
    public sealed class Editor3DMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition 3D Editor"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class Editor3DFeatures : ModBehaviour
    {
        private const string EditorType = "3D Editor";
        private readonly List<SubFeature> addedFeatures = new List<SubFeature>();
        private SoftwareType editor;

        public override void OnActivate()
        {
            if (editor != null) return;

            GameData.InitializeNow();
            SoftwareType target = GameData.GetSoftwareType(EditorType);
            SpecFeature graphics = target == null ? null : target.Features.Values.OfType<SpecFeature>()
                .SingleOrDefault(group => group.Spec == "3D");
            if (graphics == null || target.Modded)
            {
                Debug.LogWarning("Enterprise Edition 3D Editor needs the base 3D Editor feature group.");
                return;
            }

            SubFeature[] features =
            {
                Feature(graphics, "Low-polygon mesh editing", "Edit vertices and faces within a polygon budget for real-time use.", 5, 0.85, 6, 1, 0),
                Feature(graphics, "Texture mapping", "Place and scale images on the surfaces of a model.", 4, 0.9, 6, 2, 0),
                Feature(graphics, "Object library", "Save props and model parts in a library for use in other scenes.", 4, 0.95, 6, 1, 1),
                Feature(graphics, "Keyframe timeline", "Set the position, rotation, and scale of objects at specific frames.", 5, 0.85, 0, 1, 6),
                Feature(graphics, "Animation clips", "Trim, loop, and reuse motions across scenes.", 4, 0.9, 0, 2, 6),
                Feature(graphics, "Camera paths", "Set camera positions along a path to stage a shot or a cutscene.", 4, 0.95, 1, 1, 6),
                Feature(graphics, "Scene export", "Package meshes, materials, and animation for another editor or a game project.", 4, 0.9, 3, 2, 3)
            };
            if (features.Any(feature => target.Features.ContainsKey(feature.Name)))
            {
                Debug.LogWarning("Enterprise Edition 3D Editor found a conflicting feature name.");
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
            double codeArt, int modeling, int rendering, int animation)
        {
            string definition = string.Format(CultureInfo.InvariantCulture,
                "Feature\n{{\nName \"{0}\"\nDescription \"{1}\"\nLevel 1\nDevTime {2}\nCodeArt {3}\nSubmarkets [ {4}; {5}; {6} ]\n}}",
                name, description, devTime, codeArt, modeling, rendering, animation);
            return new SubFeature((TydCollection)TydFromText.ParseOne(definition), parent, EditorType, null);
        }
    }
}
