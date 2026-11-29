using System;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private static readonly string[] AudioBuildNames = { "Music Sequencer", "Sound Editing" };
        private static readonly string[][] AudioBuildOptions =
        {
            new[] { "Pattern sequencing", "Tempo maps", "Instrument layering", "Clip export" },
            new[] { "Waveform trimming", "Take management", "Level normalization", "Clip export" }
        };
        private static readonly string[] AudioBuildSpecs = { "2D", "2D", "Audio", "System" };
        private static readonly string[] AudioAdventureOptions = { "Advanced HUD", "Adaptive music", "Recorded dialog" };

        private SoftwareType ActivateAudioToolFeatures(string sourcePath)
        {
            return ActivateStockSoftwareExtension(sourcePath, "Enterprise Edition Audio Tool",
                "EnterpriseEdition.AudioTool.AudioToolFeatures", AudioToolType, 7);
        }

        private static void VerifyAudioToolBuilds(MarketSimulation market, SoftwareType stockAudio, bool reload)
        {
            var audio = market.SoftwareTypes[AudioToolType];
            var game = market.SoftwareTypes[GameSoftwareType];
            Require(!audio.Modded && audio.IsUnlocked(80) && audio.Categories.Keys.SequenceEqual(stockAudio.Categories.Keys) &&
                audio.SubMarkets.SequenceEqual(new[] { "Composing", "Mixing", "Recording" }) && audio.SupportsOS("Computer") && audio.InHouse,
                "both Audio Tool builds use the stock market, platform, and in-house path from 1980");
            RequireStockEditorFeatures(audio, stockAudio, 7);
            var interfaceGroup = (SpecFeature)audio.Features["Interface"];
            var gameAudio = (SpecFeature)game.Features["Audio"];
            Require(interfaceGroup.IsForced("Default") && interfaceGroup.Dependencies.SequenceEqual(new[] { EditorType }) &&
                gameAudio.IsForced("Adventure") && gameAudio.Dependencies.SequenceEqual(new[] { AudioToolType }),
                "the stock Interface and game Audio groups declare the two required licenses");
            foreach (var build in AudioBuildOptions)
            {
                var options = build.Select(name => audio.Features[name]).ToArray();
                Require(options.Select(feature => feature.Spec).SequenceEqual(AudioBuildSpecs) &&
                    options.All(feature => feature is SubFeature && feature.Level == 1 && feature.IsUnlocked(80)),
                    "the new audio options sit under their approved groups and are available in 1980");
            }

            string[] editorNames = EditorBuildNames.Select(name => CreativeProjectName(name, "Editor")).ToArray();
            string[] toolNames = AudioBuildNames.Select(name => CreativeProjectName(name, "Audio Tool")).ToArray();
            string[] gameNames = AudioBuildNames.Select(name => CreativeProjectName(name, "Adventure")).ToArray();
            string[] names = editorNames.Concat(toolNames).Concat(gameNames).ToArray();
            var company = GameSettings.Instance.MyCompany;
            var available2D = market.GetLatestTech("2D", SDateTime.Now(), audio.Categories["Default"], company);
            var availableAudio = market.GetLatestTech("Audio", SDateTime.Now(), game.Categories["Adventure"], company);
            if (!reload)
            {
                ShipMatchedAudioChains(market, editorNames, toolNames, gameNames, available2D, availableAudio);
                SellPilotReleases(market, names, physicalCopies: 100000);
            }

            var editors = editorNames.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            var tools = toolNames.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            Require(editors[0].ID != editors[1].ID && editors[0].TechLevels["2D"] == editors[1].TechLevels["2D"],
                "the two audio releases use different 2D Editors with the same technology");
            Require(tools[0].TechLevels["Audio"] == tools[1].TechLevels["Audio"] && tools[0].GetOSs().SequenceEqual(tools[1].GetOSs()),
                "both audio releases have the same Audio technology and Computer OS targets");
            for (int i = 0; i < tools.Length; i++)
            {
                var editor = editors[i];
                var tool = tools[i];
                var adventure = company.Products.Single(product => product.Name == gameNames[i]);
                Require(editor.Type.Name == EditorType && editor.Features.OfType<SubFeature>().Select(feature => feature.Name)
                    .ToHashSet().SetEquals(EditorBuildOptions[i]), "the license supplier shipped its Pixel Art or Print Layout options");
                Require(tool.Type == audio && tool.Category.Name == "Default" && !tool.InHouse && tool.GetTools().Count() == 1 &&
                    tool.GetOSs().Any() && tool.GetOSs().All(os => os.Category.Name == "Computer") && tool.Submarkets[i * 2] == tool.Submarkets.Max() &&
                    tool.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(AudioBuildOptions[i]),
                    tool.Name + " shipped its options and Clip export for the intended audience");
                Require(adventure.Type == game && adventure.Category.Name == "Adventure" && adventure.GetTools().Count() == 2 &&
                    adventure.GetOSs().Any() && adventure.GetOSs().All(os => os.Category.Name == "Computer") &&
                    adventure.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(AudioAdventureOptions),
                    adventure.Name + " retains the shared feature scope and its two native licenses");
                Require(tool.TechLevels["2D"].Year == editor.TechLevels["2D"].Year && editor.TechLevels["2D"].Year < available2D.Year &&
                    adventure.TechLevels["Audio"].Year == tool.TechLevels["Audio"].Year && tool.TechLevels["Audio"].Year < availableAudio.Year,
                    adventure.Name + " and its audio tool retain binding limits below available research at both stages");
                RequireCreativeLicense(tool, editor, "2D");
                RequireCreativeLicense(adventure, tool, "Audio");
                RequireCreativeLicense(adventure, editors[1 - i], "2D");
                Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                    "AUDIO audience {0} composing={1:P0} mixing={2:P0} recording={3:P0}",
                    AudioBuildNames[i], tool.Submarkets[0], tool.Submarkets[1], tool.Submarkets[2]));
            }
            LogPaidSales(names);
        }

        private static void ShipMatchedAudioChains(MarketSimulation market, string[] editorNames, string[] toolNames,
            string[] gameNames, TechLevel available2D, TechLevel availableAudio)
        {
            var editorTech = market.TechLevels["2D"].LastOrDefault(tech => tech.Year < available2D.Year);
            var audioTech = market.TechLevels["Audio"].LastOrDefault(tech => tech.Year < availableAudio.Year);
            Require(editorTech != null && audioTech != null, "the pilot can exercise both license caps below the available research");
            var workstation = BuildTestWorkstation(out _);
            var editorDesigns = editorNames.Select((name, index) =>
            {
                var design = OpenCreativeDesign(EditorType, "Default", EditorBuildOptions[index], null);
                design.FeatureCards.Single(card => card.Feature.Spec == "2D").ChangeTech(editorTech);
                return QueuePreparedCreativeDesign(design, name, EditorBuildOptions[index]);
            }).ToArray();
            Require(editorDesigns.All(design => design.TechLevels["2D"] == editorTech), "both 2D Editors are queued at the same technology");
            DevelopPilotProjects(editorDesigns, workstation: workstation);

            var products = GameSettings.Instance.MyCompany.Products;
            var editors = editorNames.Select(name => products.Single(product => product.Name == name)).ToArray();
            var audioDesigns = toolNames.Select((name, index) =>
            {
                var design = OpenCreativeDesign(AudioToolType, "Default", AudioBuildOptions[index], null);
                PickCreativeTool(design, name, editors[index]);
                ExerciseCreativeTechnologyCap(design, name, editors[index], "2D", available2D);
                design.FeatureCards.Single(card => card.Feature.Spec == "Audio").ChangeTech(audioTech);
                return QueuePreparedCreativeDesign(design, name, AudioBuildOptions[index]);
            }).ToArray();
            Require(Math.Abs(audioDesigns[0].DevTime - audioDesigns[1].DevTime) <= 1f && audioDesigns[0].OSs.SequenceEqual(audioDesigns[1].OSs) &&
                audioDesigns.All(design => design.TechLevels["Audio"] == audioTech && design.TechLevels["2D"] == editorTech),
                "the audio tools are matched for effort, OS, and both technology levels");
            Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                "AUDIO effort sequencer={0:F2} soundEditing={1:F2} osId={2} editorTech={3} available2D={4} audioTech={5} availableAudio={6}",
                audioDesigns[0].DevTime, audioDesigns[1].DevTime, audioDesigns[0].OSs[0].ID,
                editorTech.ActualYear, available2D.ActualYear, audioTech.ActualYear, availableAudio.ActualYear));
            DevelopPilotProjects(audioDesigns, workstation: workstation);

            var gameDesigns = gameNames.Select((name, index) =>
            {
                var tool = products.Single(product => product.Name == toolNames[index]);
                var design = OpenCreativeDesign(GameSoftwareType, "Adventure", AudioAdventureOptions, null);
                PickCreativeTool(design, name, editors[1 - index]);
                PickCreativeTool(design, name, tool);
                ExerciseCreativeTechnologyCap(design, name, tool, "Audio", availableAudio);
                return QueuePreparedCreativeDesign(design, name, AudioAdventureOptions);
            }).ToArray();
            DevelopPilotProjects(gameDesigns, workstation: workstation);
        }
    }
}
