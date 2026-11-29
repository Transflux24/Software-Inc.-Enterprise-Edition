using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Tyd;
using UnityEngine;

namespace EnterpriseEdition.AudioTool
{
    public sealed class AudioToolMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Audio Tool"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class AudioToolFeatures : ModBehaviour
    {
        private const string AudioToolType = "Audio Tool";
        private readonly List<SubFeature> addedFeatures = new List<SubFeature>();
        private SoftwareType audioTool;

        public override void OnActivate()
        {
            if (audioTool != null) return;

            GameData.InitializeNow();
            SoftwareType target = GameData.GetSoftwareType(AudioToolType);
            SpecFeature interfaceGroup = FindGroup(target, "2D");
            SpecFeature audio = FindGroup(target, "Audio");
            SpecFeature system = FindGroup(target, "System");
            if (target == null || target.Modded || interfaceGroup == null || audio == null || system == null)
            {
                Debug.LogWarning("Enterprise Edition Audio Tool needs the base Interface, Audio, and System feature groups.");
                return;
            }

            SubFeature[] features =
            {
                Feature(interfaceGroup, "Pattern sequencing", "Arrange repeating note and drum patterns into sections of a piece.", 5, 0.85, 6, 1, 0),
                Feature(interfaceGroup, "Tempo maps", "Set tempo changes that follow sections of a composition.", 4, 0.9, 6, 1, 1),
                Feature(audio, "Instrument layering", "Combine several instrument voices into a single part.", 4, 0.95, 6, 1, 0),
                Feature(interfaceGroup, "Waveform trimming", "Select a section of a recording and trim silence or unwanted sound.", 5, 0.85, 0, 2, 6),
                Feature(interfaceGroup, "Take management", "Label, compare, and choose between recordings of the same line or sound.", 4, 0.9, 0, 2, 6),
                Feature(audio, "Level normalization", "Adjust whole clips to a consistent peak level.", 4, 0.95, 0, 3, 6),
                Feature(system, "Clip export", "Save named music loops, effects, and dialogue clips as audio files for another project.", 4, 0.9, 2, 2, 2)
            };
            if (features.Any(feature => target.Features.ContainsKey(feature.Name)))
            {
                Debug.LogWarning("Enterprise Edition Audio Tool found a conflicting feature name.");
                return;
            }

            foreach (SubFeature feature in features)
            {
                target.Features.Add(feature.Name, feature);
                addedFeatures.Add(feature);
            }
            audioTool = target;
        }

        public override void OnDeactivate()
        {
            if (audioTool == null) return;

            foreach (SubFeature feature in addedFeatures)
            {
                FeatureBase current;
                if (audioTool.Features.TryGetValue(feature.Name, out current) && ReferenceEquals(current, feature))
                    audioTool.Features.Remove(feature.Name);
            }
            addedFeatures.Clear();
            audioTool = null;
        }

        private static SpecFeature FindGroup(SoftwareType type, string specialization)
        {
            return type == null ? null : type.Features.Values.OfType<SpecFeature>().SingleOrDefault(group => group.Spec == specialization);
        }

        private static SubFeature Feature(SpecFeature parent, string name, string description, int devTime,
            double codeArt, int composing, int mixing, int recording)
        {
            string definition = string.Format(CultureInfo.InvariantCulture,
                "Feature\n{{\nName \"{0}\"\nDescription \"{1}\"\nLevel 1\nDevTime {2}\nCodeArt {3}\nSubmarkets [ {4}; {5}; {6} ]\n}}",
                name, description, devTime, codeArt, composing, mixing, recording);
            return new SubFeature((TydCollection)TydFromText.ParseOne(definition), parent, AudioToolType, null);
        }
    }
}
