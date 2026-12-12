using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using UnityEngine;

namespace EnterpriseEdition.Awards
{
    public sealed class AwardStylesMod : ModMeta
    {
        public override string Name => "Enterprise Edition Award Styles";

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class AwardStyles : ModBehaviour
    {
        private const string AssetGroup = "EE_AwardDisplayAssets";
        private const string Stock = "Stock";
        private const string Laurel = "LaurelMedallion";
        private const string Column = "FacetedColumn";
        private const string Body = "AwardBody";
        private const string Plinth = "AwardPlinth";
        private static readonly string[] Categories = { "Employer", "Product", "Designer", "Profits" };
        private static readonly string[] DisplayStyles = { Laurel, Column };
        private static AwardStyles active;

        private readonly Dictionary<string, DisplayKit> kits = new Dictionary<string, DisplayKit>();
        private Harmony patches;
        private float nextCheck;

        public override void OnActivate()
        {
            active = this;
            patches = new Harmony("enterprise-edition.award-styles");
            patches.PatchAll(typeof(AwardStyles).Assembly);
            nextCheck = 0;
            Update();
        }

        private void Update()
        {
            if (kits.Count == Categories.Length || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 1;
            var database = ObjectDatabase.Instance;
            if (database == null || !database.GetReplacementGroup(AssetGroup, out var assets)) return;

            for (int index = 0; index < Categories.Length; index++)
            {
                string name = AwardTrophy.AwardFurn[index];
                if (kits.ContainsKey(name)) continue;
                var prefab = database.GetFurnitureComponent(name);
                if (prefab == null || prefab.ReplacementGroups.Length != 0) continue;
                var kit = DisplayKit.Register(database, prefab, assets, Categories[index]);
                if (kit == null) continue;
                kits.Add(name, kit);
                foreach (var installed in PlacedAwards().Where(item => item.name == name && item.ReplacementGroups.Length == 0))
                    kit.Bind(installed);
            }
        }

        public override void OnDeactivate()
        {
            if (active != this) return;
            active = null;
            patches?.UnpatchAll(patches.Id);
            var installed = PlacedAwards();
            foreach (var kit in kits.Values)
            {
                foreach (var item in installed.Where(item => item.name == kit.Prefab.name))
                    kit.Restore(item);
                kit.Restore(kit.Prefab);
                kit.Dispose();
            }
            kits.Clear();
        }

        private static Furniture[] PlacedAwards()
        {
            var game = GameSettings.Instance;
            return game == null || game.sRoomManager == null ? Array.Empty<Furniture>() :
                game.sRoomManager.AllFurniture.Where(item => item != null && item.Type == "Award").ToArray();
        }

        private static bool TryGetKit(Furniture item, out DisplayKit kit)
        {
            kit = null;
            return active != null && item != null && item.Type == "Award" &&
                active.kits.TryGetValue(item.name.Replace("(Clone)", ""), out kit) && kit.IsBound(item);
        }

        private static FurnitureBuilder EarnedAwardBuilder()
        {
            var builder = BuildController.Instance == null ? null : BuildController.Instance.CurrentFurnitureBuilder;
            return builder != null && builder.AwardData != null ? builder : null;
        }

        [HarmonyPatch(typeof(Furniture), nameof(Furniture.IsCustomizable))]
        private static class AwardPicker
        {
            private static void Postfix(Furniture __instance, ref bool __result)
            {
                if (__result || !TryGetKit(__instance, out _)) return;
                var builder = EarnedAwardBuilder();
                __result = builder != null && builder.FurnPrefab == __instance.gameObject;
            }
        }

        [HarmonyPatch(typeof(FurnitureBuilder), nameof(FurnitureBuilder.MakeFurn))]
        private static class AwardPlacement
        {
            private static void Prefix(GameObject furnFab, AwardTrophy.AwardData awardData, out string __state)
            {
                __state = null;
                if (awardData == null || !TryGetKit(furnFab.GetComponent<Furniture>(), out _)) return;
                var builder = EarnedAwardBuilder();
                var picker = MaterialPreviewer.Instance;
                if (builder == null || builder.AwardData != awardData || builder.FurnPrefab != furnFab ||
                    picker == null || !picker.gameObject.activeInHierarchy ||
                    picker.CurrentPrefab != furnFab.GetComponent<Furniture>()) return;
                __state = (picker.GetActiveStyle() as FurnitureStyle)?.Replacement1;
            }

            private static void Postfix(Furniture __result, AwardTrophy.AwardData awardData, string __state)
            {
                if (awardData == null || !TryGetKit(__result, out var kit)) return;
                kit.SetDisplay(__result, __state);
                __result.Parent.UpdateAwardValues();
            }
        }

        [HarmonyPatch(typeof(FurnitureStyle), nameof(FurnitureStyle.Apply))]
        private static class AwardPaintProtection
        {
            private static bool Prefix(FurnitureStyle __instance, Selectable s)
            {
                if (!TryGetKit(s as Furniture, out var kit)) return true;
                kit.SetDisplay((Furniture)s, __instance.Replacement1);
                return false;
            }
        }

        [HarmonyPatch(typeof(AwardTrophy), nameof(AwardTrophy.Start))]
        private static class AwardFinish
        {
            private static void Postfix(AwardTrophy __instance)
            {
                if (__instance.Tier == AwardTrophy.AwardTier.Platinum &&
                    !__instance.Furn.isTemporary && TryGetKit(__instance.Furn, out var kit))
                    kit.KeepGlassAtDistance(__instance.Furn);
            }
        }

        [HarmonyPatch(typeof(MaterialPreviewer), nameof(MaterialPreviewer.RenderFurniture))]
        private static class AwardPreview
        {
            private static void Postfix(MaterialPreviewer __instance, MaterialPreviewButton b)
            {
                var builder = EarnedAwardBuilder();
                var prefab = __instance.CurrentPrefab as Furniture;
                if (builder == null || !TryGetKit(prefab, out var kit) || builder.FurnPrefab != prefab.gameObject) return;
                b.Caption.text = b.Mats[0] == Laurel ? "Laurel Medallion" : b.Mats[0] == Column ? "Faceted Column" : "Vanilla";
                var earned = builder.AwardData;
                var block = new MaterialPropertyBlock();
                foreach (var renderer in __instance.Furniture.GetComponentsInChildren<MeshRenderer>())
                {
                    renderer.GetPropertyBlock(block);
                    if (renderer.name == kit.BodyRendererName)
                    {
                        if (earned.Tier == AwardTrophy.AwardTier.Platinum)
                            renderer.sharedMaterial = ObjectDatabase.Instance.GlassMaterial;
                        else
                            block.SetColor("_Color1", PreviewMetal(earned.Tier));
                    }
                    else if (renderer.name == kit.YearRendererName)
                    {
                        int year = earned.Year;
                        block.SetVector("_YearNum", new Vector4(year / 1000 % 10, year / 100 % 10, year / 10 % 10, year % 10));
                    }
                    renderer.SetPropertyBlock(block);
                    block.Clear();
                }
            }

            private static Color PreviewMetal(AwardTrophy.AwardTier tier)
            {
                switch (tier)
                {
                    case AwardTrophy.AwardTier.Gold: return new Color32(255, 193, 81, 255);
                    case AwardTrophy.AwardTier.Bronze: return new Color32(233, 112, 80, 255);
                    default: return Color.white;
                }
            }
        }

        private sealed class DisplayKit
        {
            private readonly ObjectDatabase database;
            private readonly string[] groups;
            private readonly List<Mesh> ownedMeshes = new List<Mesh>();
            private readonly FurnitureStyle[] styles = DisplayStyles.Select(style =>
                new FurnitureStyle(null, null, null, style, style)).ToArray();

            public Furniture Prefab { get; }
            public string BodyRendererName { get; }
            public string YearRendererName { get; }

            private DisplayKit(ObjectDatabase database, Furniture prefab, MeshFilter body, string category)
            {
                this.database = database;
                Prefab = prefab;
                BodyRendererName = body.name;
                YearRendererName = prefab.GetComponent<AwardTrophy>().YearRend.name;
                groups = new[] { "EE_AwardBodies_" + category, "EE_AwardPlinths_" + category };
            }

            public static DisplayKit Register(ObjectDatabase database, Furniture prefab,
                ObjectDatabase.ReplacementGroup assets, string category)
            {
                var body = prefab.Colorable.FirstOrDefault()?.GetComponent<MeshFilter>();
                var plinth = prefab.transform.Find("Cube")?.GetComponent<MeshFilter>();
                var lod = body == null ? null : body.GetComponent<LODFurn>();
                var year = prefab.GetComponent<AwardTrophy>()?.YearRend;
                if (lod == null || lod.OverrideTransform || plinth == null || year == null ||
                    lod.LOD0 == null || lod.LOD0.uv.Length == 0) return null;
                var kit = new DisplayKit(database, prefab, body, category);
                if (kit.groups.Any(database.ModdedReplacements.ContainsKey)) return null;

                var metal = body.GetComponent<MeshRenderer>().sharedMaterial;
                var bodyModels = new List<ObjectDatabase.ReplacementObject>
                {
                    Model(Stock, Body, lod.LOD0, metal, prefab.Thumbnail, lod.LOD1, lod.LOD2)
                };
                var plinthModels = new List<ObjectDatabase.ReplacementObject>
                {
                    Model(Stock, Plinth, plinth.sharedMesh, plinth.GetComponent<MeshRenderer>().sharedMaterial, prefab.Thumbnail)
                };
                foreach (var style in DisplayStyles)
                {
                    if (!assets.GetReplacement(style, out var source) ||
                        !source.GetMesh(category, out var bodyAsset) || bodyAsset.Item1 == null ||
                        !source.GetMesh("Plinth", out var plinthAsset) || plinthAsset.Item1 == null)
                    {
                        kit.DisposeMeshes();
                        return null;
                    }
                    var sculpt = kit.LocalMesh(body, bodyAsset.Item1);
                    // The award's own tier shader samples the same finish swatch on the new sculpture.
                    sculpt.uv = Enumerable.Repeat(lod.LOD0.uv[0], sculpt.vertexCount).ToArray();
                    bodyModels.Add(Model(style, Body, sculpt, metal, source.Thumbnail, sculpt, sculpt));
                    plinthModels.Add(Model(style, Plinth, kit.LocalMesh(plinth, plinthAsset.Item1), source.Material, source.Thumbnail));
                }
                database.ModdedReplacements.Add(kit.groups[0], new ObjectDatabase.ReplacementGroup
                    { Name = kit.groups[0], Replacements = bodyModels });
                database.ModdedReplacements.Add(kit.groups[1], new ObjectDatabase.ReplacementGroup
                    { Name = kit.groups[1], Replacements = plinthModels });
                kit.Bind(prefab);
                prefab.AltStyles.AddRange(kit.styles);
                return kit;
            }

            private Mesh LocalMesh(MeshFilter target, Mesh source)
            {
                var mesh = new Mesh { name = source.name };
                mesh.CombineMeshes(new[] { new CombineInstance
                {
                    mesh = source,
                    transform = target.transform.worldToLocalMatrix * Prefab.transform.localToWorldMatrix
                } });
                ownedMeshes.Add(mesh);
                return mesh;
            }

            private static ObjectDatabase.ReplacementObject Model(string name, string part, Mesh mesh, Material material,
                Sprite thumbnail, Mesh lod1 = null, Mesh lod2 = null)
            {
                return new ObjectDatabase.ReplacementObject
                {
                    Name = name, Material = material, Thumbnail = thumbnail,
                    Keys = new List<ObjectDatabase.ReplacementKey>
                    {
                        new ObjectDatabase.ReplacementKey { Key = part, Mesh = mesh, LOD1 = lod1, LOD2 = lod2 }
                    }
                };
            }

            public void Bind(Furniture item)
            {
                var body = item.Colorable[0].GetComponent<MeshFilter>();
                var plinth = item.transform.Find("Cube").GetComponent<MeshFilter>();
                item.ReplacementMeshes = new[] { Slot(body, Body, false), Slot(plinth, Plinth, true) };
                item.ReplacementGroups = groups;
                item.Replacements = new[] { Stock, Stock };
            }

            private static ReplacementMesh Slot(MeshFilter mesh, string key, bool replaceMaterial)
            {
                var slot = mesh.gameObject.AddComponent<ReplacementMesh>();
                slot.ReplacementName = key;
                slot.MF = mesh;
                slot.MR = mesh.GetComponent<MeshRenderer>();
                slot.LOD = mesh.GetComponent<LODFurn>();
                slot.HasLOD = slot.LOD != null;
                slot.ReplaceMaterial = replaceMaterial;
                return slot;
            }

            public bool IsBound(Furniture item)
            {
                return item.ReplacementGroups.SequenceEqual(groups);
            }

            public void SetDisplay(Furniture item, string display)
            {
                if (display != Laurel && display != Column) display = Stock;
                item.SetReplacement(0, display);
                item.SetReplacement(1, display);
                var trophy = item.GetComponent<AwardTrophy>();
                // AwardTrophy.Start applies the tier finish at placement and after loading.
                if (item.DisableInitColor && trophy.Tier == AwardTrophy.AwardTier.Platinum)
                    KeepGlassAtDistance(item);
            }

            public void KeepGlassAtDistance(Furniture item)
            {
                var lod = item.ReplacementMeshes[0].LOD;
                if (lod.OverrideMaterial)
                    lod.Mat0 = lod.Mat1 = lod.Mat2 = database.GlassMaterial;
            }

            public void Restore(Furniture item)
            {
                if (!IsBound(item)) return;
                SetDisplay(item, Stock);
                foreach (var slot in item.ReplacementMeshes) Destroy(slot);
                item.ReplacementMeshes = Array.Empty<ReplacementMesh>();
                item.ReplacementGroups = Array.Empty<string>();
                item.Replacements = Array.Empty<string>();
                foreach (var style in styles) item.AltStyles.Remove(style);
            }

            public void Dispose()
            {
                foreach (string group in groups) database.ModdedReplacements.Remove(group);
                DisposeMeshes();
            }

            private void DisposeMeshes()
            {
                foreach (var mesh in ownedMeshes) Destroy(mesh);
            }
        }
    }
}
