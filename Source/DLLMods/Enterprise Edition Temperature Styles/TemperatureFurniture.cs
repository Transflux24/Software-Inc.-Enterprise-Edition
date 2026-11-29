using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Object = UnityEngine.Object;

namespace EnterpriseEdition.Temperature
{
    public sealed class TemperatureFurnitureMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Temperature Styles"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class TemperatureFurnitureBehaviour : ModBehaviour
    {
        private readonly FixtureStyle[] styles =
        {
            new FixtureStyle("Small Heater", "ReflectorDishHeater",
                new Color32(217, 201, 170, 255), new Color32(113, 122, 89, 255),
                null, null, "HeaterMesh"),
            new FixtureStyle("Ceiling Fan", "ThreeBladeSweepFan",
                new Color32(68, 75, 79, 255), new Color32(231, 225, 210, 255),
                new Color32(146, 107, 73, 255), new Color32(193, 168, 127, 255), "Box (1)", "Fans"),
            new FixtureStyle("Radiator", "CastIronColumnRadiator",
                new Color32(209, 200, 181, 255), new Color32(74, 77, 77, 255),
                null, null, "Radiator"),
            new FixtureStyle("AC Unit", "SteppedThroughWallAC",
                new Color32(203, 186, 158, 255), new Color32(184, 182, 174, 255),
                new Color32(92, 75, 64, 255), new Color32(70, 76, 80, 255), "ACUnitMesh"),
            new FixtureStyle("Large Radiator", "LowBaseboardConvector",
                new Color32(223, 218, 208, 255), new Color32(87, 99, 107, 255),
                null, null, "Radiator"),
            new FixtureStyle("Roof AC", "TwinFanRoofUnit",
                new Color32(169, 175, 176, 255), new Color32(180, 163, 132, 255),
                null, null, "Top"),
            new FixtureStyle("Central Heating", "SectionalGasBoiler",
                new Color32(89, 98, 80, 255), new Color32(133, 69, 56, 255),
                new Color32(43, 45, 43, 255), new Color32(70, 72, 72, 255), "HeaterMesh"),
            new FixtureStyle("Ventilation", "RoundWallDiffuser",
                new Color32(225, 221, 210, 255), new Color32(161, 168, 171, 255),
                null, null, "Ventilator"),
            new FixtureStyle("Industrial ventilation", "HoodedServerExhaust",
                new Color32(165, 173, 176, 255), new Color32(63, 69, 72, 255),
                new Color32(69, 77, 81, 255), new Color32(49, 55, 57, 255), "Casing"),
            new FixtureStyle("Electric Radiator", "EnamelRadiantBar",
                new Color32(215, 196, 164, 255), new Color32(66, 69, 68, 255),
                null, null, "Radiator"),
            new FixtureStyle("Heat pump", "SideDischargeHeatPump",
                new Color32(173, 181, 184, 255), new Color32(177, 159, 129, 255),
                new Color32(64, 72, 75, 255), new Color32(67, 72, 61, 255), "Top (1)"),
            new FixtureStyle("Ceiling AC", "TwinSlotCeilingBeam",
                new Color32(228, 226, 218, 255), new Color32(176, 183, 186, 255),
                new Color32(170, 174, 176, 255), new Color32(66, 73, 78, 255), "Ventilator"),
            new FixtureStyle("Heating Floor Grill", "CastIronBarRegister",
                new Color32(81, 78, 72, 255), new Color32(118, 97, 77, 255),
                null, null, "Grill"),
            new FixtureStyle("Cooling Floor Grill", "BrushedAluminumSlotRegister",
                new Color32(184, 192, 196, 255), new Color32(116, 126, 132, 255),
                null, null, "Grill")
        };
        private float nextRegistration;

        public override void OnActivate()
        {
            RegisterStyles();
        }

        public override void OnDeactivate()
        {
            foreach (FixtureStyle style in styles)
                style.Unregister();
        }

        private void Update()
        {
            if (Time.unscaledTime < nextRegistration) return;
            nextRegistration = Time.unscaledTime + 1f;
            RegisterStyles();
        }

        private void RegisterStyles()
        {
            var database = ObjectDatabase.Instance;
            foreach (FixtureStyle style in styles)
                style.Register(database);
        }
    }

    internal sealed class FixtureStyle
    {
        private const string AssetGroup = "EE_TemperatureAssets";
        private const string Stock = "Stock";
        private static readonly string[] PartKeys = { "Body", "Blades" };

        private readonly string furnitureId;
        private readonly string styleName;
        private readonly string groupName;
        private readonly string[] rendererNames;
        private readonly FurnitureStyle[] presets;
        private ObjectDatabase database;
        private Furniture prefab;
        private Mesh sourceBody;
        private ObjectDatabase.ReplacementGroup group;
        private List<ObjectDatabase.ReplacementKey> modelMeshes;
        private string[] originalGroups;
        private string[] originalReplacements;
        private ReplacementMesh[] originalSlots;

        public FixtureStyle(string furnitureId, string styleName, Color firstBody, Color secondBody,
            SVector3 firstTrim, SVector3 secondTrim, params string[] rendererNames)
        {
            this.furnitureId = furnitureId;
            this.styleName = styleName;
            this.rendererNames = rendererNames;
            groupName = "EE_" + styleName + "Styles";
            presets = new[]
            {
                new FurnitureStyle(firstBody, firstTrim, null, styleName, null),
                new FurnitureStyle(secondBody, secondTrim, null, styleName, null)
            };
        }

        public void Register(ObjectDatabase current)
        {
            ObjectDatabase.ReplacementGroup assets;
            ObjectDatabase.ReplacementObject authored;
            ValueTuple<Mesh, Mesh, Mesh> body;
            if (current == null || !current.GetReplacementGroup(AssetGroup, out assets) ||
                !assets.GetReplacement(styleName, out authored) ||
                !authored.GetMesh(PartKeys[0], out body) || body.Item1 == null)
            {
                Unregister();
                return;
            }

            Furniture original = current.GetFurnitureComponent(furnitureId);
            if (database == current && original == prefab && sourceBody == body.Item1) return;
            Unregister();
            if (original == null || (original.ReplacementGroups != null && original.ReplacementGroups.Length != 0) ||
                current.ModdedReplacements.ContainsKey(groupName))
                return;

            var filters = FindParts(original);
            if (filters == null) return;
            var stockMaterial = filters[0].GetComponent<MeshRenderer>().sharedMaterial;
            var stockMeshes = new List<ObjectDatabase.ReplacementKey>();
            var imported = new List<Mesh>();
            for (int i = 0; i < filters.Length; i++)
            {
                var filter = filters[i];
                var lod = filter.GetComponent<LODFurn>();
                if (filter.GetComponent<MeshRenderer>().sharedMaterial != stockMaterial ||
                    (lod != null && (lod.OverrideTransform || lod.OverrideMaterial)))
                    return;

                ValueTuple<Mesh, Mesh, Mesh> key;
                if (!authored.GetMesh(PartKeys[i], out key) || key.Item1 == null) return;
                imported.Add(key.Item1);
                stockMeshes.Add(new ObjectDatabase.ReplacementKey
                {
                    Key = PartKeys[i],
                    Mesh = lod == null ? filter.sharedMesh : lod.LOD0,
                    LOD1 = lod == null ? null : lod.LOD1,
                    LOD2 = lod == null ? null : lod.LOD2
                });
            }

            modelMeshes = new List<ObjectDatabase.ReplacementKey>();
            for (int i = 0; i < filters.Length; i++)
            {
                // Meshes are authored relative to the furniture root. Keep the native child
                // transforms, including the fan's animated blade pivot, in place.
                var mesh = new Mesh { name = imported[i].name + " (" + PartKeys[i] + ")" };
                mesh.CombineMeshes(new[]
                {
                    new CombineInstance
                    {
                        mesh = imported[i],
                        transform = filters[i].transform.worldToLocalMatrix * original.transform.localToWorldMatrix
                    }
                });
                modelMeshes.Add(new ObjectDatabase.ReplacementKey
                {
                    Key = PartKeys[i], Mesh = mesh, LOD1 = mesh, LOD2 = mesh
                });
            }

            database = current;
            prefab = original;
            sourceBody = body.Item1;
            originalGroups = original.ReplacementGroups;
            originalReplacements = original.Replacements;
            originalSlots = original.ReplacementMeshes;
            group = new ObjectDatabase.ReplacementGroup
            {
                Name = groupName,
                Replacements = new List<ObjectDatabase.ReplacementObject>
                {
                    new ObjectDatabase.ReplacementObject
                    {
                        Name = Stock, Material = stockMaterial, Thumbnail = original.Thumbnail, Keys = stockMeshes
                    },
                    new ObjectDatabase.ReplacementObject
                    {
                        Name = styleName, Material = authored.Material, Thumbnail = authored.Thumbnail, Keys = modelMeshes
                    }
                }
            };
            database.ModdedReplacements[groupName] = group;
            Bind(original, filters);
            prefab.AltStyles.AddRange(presets);
            foreach (Furniture piece in Object.FindObjectsOfType<Furniture>())
            {
                if (piece == original || piece.name != furnitureId ||
                    (piece.ReplacementGroups != null && piece.ReplacementGroups.Length != 0)) continue;
                var placedFilters = FindParts(piece);
                if (placedFilters != null)
                    Bind(piece, placedFilters);
            }
        }

        private MeshFilter[] FindParts(Furniture piece)
        {
            var filters = piece.GetComponentsInChildren<MeshFilter>(true);
            var result = rendererNames.Select(name => Array.Find(filters,
                filter => filter.name == name && filter.sharedMesh != null && filter.GetComponent<MeshRenderer>() != null)).ToArray();
            return result.Any(filter => filter == null) ? null : result;
        }

        private void Bind(Furniture piece, MeshFilter[] filters)
        {
            var slots = new ReplacementMesh[filters.Length];
            for (int i = 0; i < filters.Length; i++)
            {
                var filter = filters[i];
                var slot = filter.gameObject.AddComponent<ReplacementMesh>();
                slot.MF = filter;
                slot.MR = filter.GetComponent<MeshRenderer>();
                slot.LOD = filter.GetComponent<LODFurn>();
                slot.HasLOD = slot.LOD != null;
                slot.ReplacementName = PartKeys[i];
                slot.ReplaceMaterial = true;
                slots[i] = slot;
            }
            piece.ReplacementMeshes = slots;
            piece.ReplacementGroups = new[] { groupName };
            piece.Replacements = new[] { Stock };
        }

        public void Unregister()
        {
            if (database == null) return;
            foreach (Furniture piece in Object.FindObjectsOfType<Furniture>())
            {
                if (piece != prefab && piece.name == furnitureId)
                    Restore(piece);
            }
            if (prefab != null)
            {
                foreach (FurnitureStyle preset in presets)
                    prefab.AltStyles.Remove(preset);
                Restore(prefab);
            }
            ObjectDatabase.ReplacementGroup registered;
            if (database.ModdedReplacements.TryGetValue(groupName, out registered) &&
                registered.Replacements == group.Replacements)
                database.ModdedReplacements.Remove(groupName);
            foreach (var part in modelMeshes)
                Object.Destroy(part.Mesh);
            database = null;
            prefab = null;
            sourceBody = null;
            group = default(ObjectDatabase.ReplacementGroup);
            modelMeshes = null;
        }

        private void Restore(Furniture piece)
        {
            if (piece.ReplacementGroups == null || piece.ReplacementGroups.Length != 1 ||
                piece.ReplacementGroups[0] != groupName)
                return;
            piece.SetReplacement(0, Stock);
            foreach (var slot in piece.ReplacementMeshes)
                Object.Destroy(slot);
            piece.ReplacementMeshes = originalSlots;
            piece.ReplacementGroups = originalGroups;
            piece.Replacements = originalReplacements;
        }
    }
}
