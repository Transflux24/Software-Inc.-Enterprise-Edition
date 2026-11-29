using System;
using System.IO;
using System.Linq;
using System.Reflection;
using DynamicCSharp;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string OfficeType = "Office Software";
        private static readonly string[] OfficeProjects = { "Pilot Word Processor", "Pilot Spreadsheet", "Pilot Presentation" };
        private static readonly string[][] OfficeBuilds =
        {
            new[] { "Paragraph styles", "Mail merge", "Auto page layout" },
            new[] { "Formula references", "Sort and filter", "Financial math library" },
            new[] { "Slide masters", "Speaker notes", "Slide templates" }
        };

        private SoftwareType ActivateOfficeFeatures(string sourcePath)
        {
            return ActivateStockSoftwareExtension(sourcePath, "Enterprise Edition Office Software",
                "EnterpriseEdition.OfficeSoftware.OfficeSoftwareFeatures", OfficeType, 9);
        }

        private SoftwareType ActivateStockSoftwareExtension(string sourcePath, string modName, string behaviourName,
            string softwareType, int addedFeatures)
        {
            SoftwareType baseline = GameData.GetSoftwareType(softwareType).Clone();
            var domainField = typeof(ModController).GetField("_modDomain", BindingFlags.NonPublic | BindingFlags.Instance);
            var domain = (ScriptDomain)domainField.GetValue(ModController.Instance);
            string source = ModController.InjectTryBlocks(File.ReadAllText(sourcePath), modName);
            var compiled = domain.CompileAndLoadScriptSources(modName.Replace(" ", ""),
                new[] { Path.GetFileName(sourcePath) }, new[] { source }, ScriptDomain.HackLevel.DENY);
            Require(compiled != null, "the game's code-mod compiler accepted " + modName + ": " +
                string.Join(" | ", domain.CompilerService.Errors.ToArray()));
            Type behaviour = compiled.RawAssembly.GetType(behaviourName, throwOnError: true);
            var extension = (ModBehaviour)gameObject.AddComponent(behaviour);
            extension.OnActivate();
            extension.OnActivate();
            Require(GameData.GetSoftwareType(softwareType).Features.Count == baseline.Features.Count + addedFeatures,
                modName + " added its features once");
            extension.OnDeactivate();
            Require(GameData.GetSoftwareType(softwareType).Features.Keys.SequenceEqual(baseline.Features.Keys),
                "deactivating the extension restores the base " + softwareType + " definition");
            extension.OnActivate();
            return baseline;
        }

        private static void VerifyOfficeSoftware(MarketSimulation market, SoftwareType baseline, bool reload)
        {
            SoftwareType office = market.SoftwareTypes[OfficeType];
            Require(office.Categories.Count == 1 && office.Categories.ContainsKey("Default") &&
                office.SubMarkets.SequenceEqual(baseline.SubMarkets), "all three Office audiences share the original market");
            var originalFeatures = office.Features.Values.Take(baseline.Features.Count).ToArray();
            Require(originalFeatures.Select(feature => feature.Name).SequenceEqual(baseline.Features.Keys) &&
                originalFeatures.Select(feature => feature.ID).SequenceEqual(
                    Enumerable.Range(1, baseline.Features.Count).Select(id => (uint)id)),
                "all stock Office features retain their IDs and order");
            var contentPack = office.AddOns["Content Pack"];
            Require(contentPack.Features.Keys.SequenceEqual(baseline.AddOns["Content Pack"].Features.Keys),
                "the stock Content Pack retains its features");
            foreach (var gate in new[] { Tuple.Create("Track changes", 1990), Tuple.Create("Pivot tables", 1990), Tuple.Create("Presenter view", 1995) })
            {
                FeatureBase feature = office.Features[gate.Item1];
                int unlock = gate.Item2 - 1900;
                Require(!feature.IsUnlocked(unlock - 1) && feature.IsUnlocked(unlock), gate.Item1 + " has its intended unlock year");
            }
            Debug.Log(Prefix + "OFFICE catalogAdditions=" + (office.Features.Count - baseline.Features.Count) +
                " contentPackOptions=" + contentPack.Features.Count);

            if (!reload)
            {
                for (int i = 0; i < OfficeProjects.Length; i++) QueueOfficeDesign(OfficeProjects[i], OfficeBuilds[i]);
                DevelopAndSell(market, GameSettings.Instance.MyCompany.WorkItems.OfType<DesignDocument>(), OfficeProjects,
                    physicalCopies: 100000);
            }

            var products = GameSettings.Instance.MyCompany.Products;
            for (int i = 0; i < OfficeProjects.Length; i++)
            {
                SoftwareProduct product = products.Single(release => release.Name == OfficeProjects[i]);
                Require(product.Type == office && product.Category.Name == "Default" &&
                    OfficeBuilds[i].All(name => product.Features.Any(feature => feature.Name == name)),
                    product.Name + " shipped its selected features in the shared Office market");
                var editor = product.GetTools().Single(tool => tool.Item1.Type.Name == EditorType).Item1;
                Debug.Log(Prefix + "TOOL " + product.Name + " editorId=" + editor.ID);
            }
            LogPaidSales(OfficeProjects);
        }

        private static void QueueOfficeDesign(string name, string[] choices)
        {
            DesignDocumentWindow design = HUD.Instance.docWindow;
            design.ShowWith(OfficeType, "Default");
            SelectOnlyFeatures(design, choices);
            Require(design.GetNeedProducts().ContainsKey(EditorType), "the Office design has a 2D Editor license");
            design.ProductName.text = name;
            design.SelectDefaultPrice();
            design.DevelopNow(null, instaDevelop: false);
        }
    }
}
