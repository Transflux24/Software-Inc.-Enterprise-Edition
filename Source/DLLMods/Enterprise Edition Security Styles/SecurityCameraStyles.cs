using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Object = UnityEngine.Object;

namespace EnterpriseEdition.Security
{
    public sealed class SecurityStylesMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Security Styles"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class SecurityCameraStyles : ModBehaviour
    {
        private const string Box = "VintageBoxCamera";
        private const string Dome = "SmokedDomeCamera";
        private const string Yoke = "YokeMountCamera";
        private const string Checkpoint = "SteelCheckpointCounter";
        private const string Rack = "CRTRackConsole";
        private const string Lobby = "OpenLobbyPost";
        private const string Lcd = "LowLCDConsole";
        private const string ServiceBench = "ElectronicsServiceBench";
        private const string WalnutReception = "CurvedWalnutReception";
        private const string OperationsPod = "SlimOperationsPod";
        private const string FoldedReception = "FoldedShellReception";
        private static readonly string[] SmokeAlarms = { "EE_CeilingSmokeAlarm", "EE_WallSmokeAlarm" };
        private readonly List<AudioSource> alarmAudio = new List<AudioSource>();

        private readonly SecurityFixtureStyles[] fixtures =
        {
            new SecurityFixtureStyles("Security camera", "EE_SecurityCameraAssets", "EE_SecurityCameraStyles",
                new[] { "Mount", "Head" }, new[] { "AlarmMesh", "AlarmMesh/AlarmMesh (1)" }, "Hardware or dome", null, null,
                new FurnitureStyle(new Color32(216, 207, 187, 255), null, new Color32(37, 41, 42, 255), Box, null),
                new FurnitureStyle(new Color32(118, 121, 107, 255), null, new Color32(157, 169, 171, 255), Box, null),
                new FurnitureStyle(new Color32(226, 228, 226, 255), null, new Color32(86, 89, 92, 255), Dome, null),
                new FurnitureStyle(new Color32(56, 61, 64, 255), null, new Color32(109, 89, 78, 255), Dome, null),
                new FurnitureStyle(new Color32(225, 224, 212, 255), null, new Color32(66, 72, 75, 255), Yoke, null),
                new FurnitureStyle(new Color32(89, 100, 107, 255), null, new Color32(38, 41, 43, 255), Yoke, null)),
            new SecurityFixtureStyles("Security Desk", "EE_SecurityDeskAssets", "EE_SecurityDeskStyles",
                new[] { "Body" }, new[] { "CheapOfficeChair" }, null, null, null,
                new FurnitureStyle(new Color32(189, 182, 162, 255), new Color32(67, 73, 75, 255), null, Checkpoint, null),
                new FurnitureStyle(new Color32(85, 120, 142, 255), new Color32(122, 133, 136, 255), null, Checkpoint, null),
                new FurnitureStyle(new Color32(201, 174, 124, 255), new Color32(64, 70, 73, 255), null, Lobby, null),
                new FurnitureStyle(new Color32(117, 82, 56, 255), new Color32(231, 224, 205, 255), null, Lobby, null)),
            new SecurityFixtureStyles("Surveillance Desk", "EE_SecurityDeskAssets", "EE_SurveillanceDeskStyles",
                new[] { "Body", "Display1", "Display2", "Display3", "Display4" },
                new[] { "SurveillanceDesk_Cube.001", "ScreenBL_Cube.005", "ScreenBR_Cube.004", "ScreenTL_Cube.003", "ScreenTR_Cube.006" },
                null, Lcd, null,
                new FurnitureStyle(new Color32(218, 209, 184, 255), new Color32(65, 71, 72, 255), null, Rack, null),
                new FurnitureStyle(new Color32(111, 117, 103, 255), new Color32(39, 43, 45, 255), null, Rack, null),
                new FurnitureStyle(new Color32(211, 216, 218, 255), new Color32(65, 73, 77, 255), null, Lcd, null),
                new FurnitureStyle(new Color32(65, 71, 75, 255), new Color32(99, 127, 145, 255), null, Lcd, null)),
            new SecurityFixtureStyles("IT Desk", "EE_StaffDeskAssets", "EE_ITDeskStyles",
                new[] { "Body", "Terminal", "Display" },
                new[] { "IT90Temp/90PC.002", "IT90Temp/90PC.001", "IT90Temp/default" }, null, OperationsPod, "Terminal",
                new FurnitureStyle(new Color32(222, 214, 189, 255), new Color32(54, 89, 99, 255), null, ServiceBench, null),
                new FurnitureStyle(new Color32(172, 165, 155, 255), new Color32(104, 112, 90, 255), null, ServiceBench, null),
                new FurnitureStyle(new Color32(209, 215, 217, 255), new Color32(83, 106, 128, 255), null, OperationsPod, null),
                new FurnitureStyle(new Color32(66, 73, 75, 255), new Color32(87, 130, 120, 255), null, OperationsPod, null)),
            new SecurityFixtureStyles("Reception desk", "EE_StaffDeskAssets", "EE_ReceptionDeskStyles",
                new[] { "Body" }, new[] { "Desk" }, null, null, null,
                new FurnitureStyle(new Color32(118, 80, 57, 255), new Color32(165, 146, 107, 255), null, WalnutReception, null),
                new FurnitureStyle(new Color32(199, 171, 122, 255), new Color32(231, 220, 196, 255), null, WalnutReception, null),
                new FurnitureStyle(new Color32(232, 230, 219, 255), new Color32(78, 91, 104, 255), null, FoldedReception, null),
                new FurnitureStyle(new Color32(65, 69, 72, 255), new Color32(168, 112, 92, 255), null, FoldedReception, null))
        };
        private float nextRegistration;

        public override void OnActivate()
        {
            RegisterFixtures();
        }

        public override void OnDeactivate()
        {
            foreach (var fixture in fixtures) fixture.Unregister();
            foreach (var source in alarmAudio)
            {
                if (source == null) continue;
                source.GetComponent<Furniture>().AudioSrc = null;
                Destroy(source);
            }
            alarmAudio.Clear();
        }

        private void Update()
        {
            if (Time.unscaledTime < nextRegistration) return;
            nextRegistration = Time.unscaledTime + 1f;
            RegisterFixtures();
        }

        private void RegisterFixtures()
        {
            var database = ObjectDatabase.Instance;
            foreach (var fixture in fixtures) fixture.Register(database);
            RegisterAlarmAudio(database);
        }

        private void RegisterAlarmAudio(ObjectDatabase database)
        {
            if (database == null) return;
            var stock = database.GetFurnitureComponent("Fire Alarm");
            var reference = stock == null ? null : stock.GetComponent<AudioSource>();
            if (reference == null || reference.clip == null) return;

            foreach (string id in SmokeAlarms)
            {
                var alarm = database.GetFurnitureComponent(id);
                if (alarm == null || alarm.GetComponent<AudioSource>() != null) continue;
                var audio = alarm.gameObject.AddComponent<AudioSource>();
                audio.playOnAwake = false;
                audio.clip = reference.clip;
                audio.loop = reference.loop;
                audio.volume = reference.volume;
                audio.pitch = reference.pitch;
                audio.spatialBlend = reference.spatialBlend;
                audio.minDistance = reference.minDistance;
                audio.maxDistance = reference.maxDistance;
                audio.rolloffMode = reference.rolloffMode;
                audio.outputAudioMixerGroup = reference.outputAudioMixerGroup;
                alarm.AudioSrc = audio;
                alarmAudio.Add(audio);
            }
        }
    }

    internal sealed class SecurityFixtureStyles
    {
        private const string Stock = "Stock";
        private readonly string furnitureId;
        private readonly string assetGroup;
        private readonly string groupName;
        private readonly string[] partKeys;
        private readonly string[] partPaths;
        private readonly string thirdPaintLabel;
        private readonly string customMeshStyle;
        private readonly string hiddenPart;
        private readonly int paintableParts;
        private readonly FurnitureStyle[] presets;
        private readonly string[] styleNames;
        private ObjectDatabase database;
        private Furniture prefab;
        private ObjectDatabase.ReplacementGroup group;
        private List<ObjectDatabase.ReplacementObject> source;
        private readonly List<Mesh> meshes = new List<Mesh>();
        private string[] originalGroups;
        private string[] originalReplacements;
        private ReplacementMesh[] originalSlots;
        private bool originalTrimEnabled;
        private string originalTrimName;
        private KeyValuePair<FurnitureStyle, string>[] stockPaints;
        public SecurityFixtureStyles(string furnitureId, string assetGroup, string groupName,
            string[] partKeys, string[] partPaths, string thirdPaintLabel, string customMeshStyle, string hiddenPart,
            params FurnitureStyle[] presets)
        {
            this.furnitureId = furnitureId;
            this.assetGroup = assetGroup;
            this.groupName = groupName;
            this.partKeys = partKeys;
            this.partPaths = partPaths;
            this.thirdPaintLabel = thirdPaintLabel;
            this.customMeshStyle = customMeshStyle;
            this.hiddenPart = hiddenPart;
            paintableParts = customMeshStyle == null ? partKeys.Length : 1;
            this.presets = presets;
            styleNames = presets.Select(preset => preset.Replacement1).Distinct().ToArray();
        }

        public void Register(ObjectDatabase current)
        {
            ObjectDatabase.ReplacementGroup assets;
            if (current == null || !current.GetReplacementGroup(assetGroup, out assets))
            {
                Unregister();
                return;
            }
            var furniture = current.GetFurnitureComponent(furnitureId);
            if (database == current && prefab == furniture && source == assets.Replacements) return;
            Unregister();
            if (furniture == null || (furniture.ReplacementGroups != null && furniture.ReplacementGroups.Length != 0) ||
                current.ModdedReplacements.ContainsKey(groupName)) return;

            var filters = FindParts(furniture);
            if (filters == null) return;
            var stockMaterial = filters[0].GetComponent<MeshRenderer>().sharedMaterial;
            var stock = new List<ObjectDatabase.ReplacementKey>();
            for (int i = 0; i < filters.Length; i++)
            {
                var lod = filters[i].GetComponent<LODFurn>();
                if (i < paintableParts)
                {
                    if ((lod != null && (lod.OverrideTransform || lod.OverrideMaterial)) ||
                        filters[i].GetComponent<MeshRenderer>().sharedMaterial != stockMaterial) return;
                }
                else if (lod != null) return;
                stock.Add(new ObjectDatabase.ReplacementKey
                {
                    Key = partKeys[i],
                    Mesh = lod == null ? filters[i].sharedMesh : lod.LOD0,
                    LOD1 = lod == null ? null : lod.LOD1,
                    LOD2 = lod == null ? null : lod.LOD2
                });
            }
            var imported = new List<ObjectDatabase.ReplacementObject>();
            foreach (string style in styleNames)
            {
                ObjectDatabase.ReplacementObject replacement;
                if (!assets.GetReplacement(style, out replacement)) return;
                int partCount = style == customMeshStyle ? partKeys.Length : paintableParts;
                for (int i = 0; i < partCount; i++)
                {
                    if (i >= paintableParts && partKeys[i] == hiddenPart) continue;
                    ValueTuple<Mesh, Mesh, Mesh> candidate;
                    if (!replacement.GetMesh(partKeys[i], out candidate) || candidate.Item1 == null) return;
                }
                imported.Add(replacement);
            }

            var replacements = new List<ObjectDatabase.ReplacementObject>
            {
                new ObjectDatabase.ReplacementObject
                    { Name = Stock, Keys = stock, Material = stockMaterial, Thumbnail = furniture.Thumbnail }
            };
            foreach (var model in imported)
            {
                var keys = new List<ObjectDatabase.ReplacementKey>();
                for (int i = 0; i < filters.Length; i++)
                {
                    if (i >= paintableParts && model.Name != customMeshStyle)
                    {
                        keys.Add(stock[i]);
                        continue;
                    }
                    var mesh = new Mesh { name = model.Name + " (" + partKeys[i] + ")" };
                    // An empty replacement hides the old CRT case while retaining its native renderer.
                    if (i < paintableParts || partKeys[i] != hiddenPart)
                    {
                        ValueTuple<Mesh, Mesh, Mesh> importedMesh;
                        model.GetMesh(partKeys[i], out importedMesh);
                        // Convert the authored mesh into the stock child's coordinate space.
                        mesh.CombineMeshes(new[]
                        {
                            new CombineInstance
                            {
                                mesh = importedMesh.Item1,
                                transform = filters[i].transform.worldToLocalMatrix * furniture.transform.localToWorldMatrix
                            }
                        });
                    }
                    meshes.Add(mesh);
                    keys.Add(new ObjectDatabase.ReplacementKey
                        { Key = partKeys[i], Mesh = mesh, LOD1 = mesh, LOD2 = mesh });
                }
                replacements.Add(new ObjectDatabase.ReplacementObject
                    { Name = model.Name, Keys = keys, Material = model.Material, Thumbnail = model.Thumbnail });
            }

            database = current;
            prefab = furniture;
            source = assets.Replacements;
            originalGroups = prefab.ReplacementGroups;
            originalReplacements = prefab.Replacements;
            originalSlots = prefab.ReplacementMeshes;
            originalTrimEnabled = prefab.ColorTertiaryEnabled;
            originalTrimName = prefab.TertiaryColorName;
            group = new ObjectDatabase.ReplacementGroup { Name = groupName, Replacements = replacements };
            database.ModdedReplacements.Add(groupName, group);
            Bind(prefab, filters);
            // Existing color-only presets must switch back to the stock mesh too.
            stockPaints = prefab.AltStyles.Where(paint => string.IsNullOrEmpty(paint.Replacement1))
                .Select(paint => new KeyValuePair<FurnitureStyle, string>(paint, paint.Replacement1)).ToArray();
            foreach (var paint in stockPaints) paint.Key.Replacement1 = Stock;
            prefab.AltStyles.AddRange(presets);
            foreach (var placed in PlacedFurniture())
            {
                if (placed == prefab || (placed.ReplacementGroups != null && placed.ReplacementGroups.Length != 0))
                    continue;
                var installed = FindParts(placed);
                if (installed != null) Bind(placed, installed);
            }
        }

        private IEnumerable<Furniture> PlacedFurniture()
        {
            var game = GameSettings.Instance;
            if (game == null || game.sRoomManager == null) return Enumerable.Empty<Furniture>();
            return game.sRoomManager.AllFurniture.Where(item => item != null && item.name == furnitureId).ToArray();
        }

        private MeshFilter[] FindParts(Furniture furniture)
        {
            var filters = new MeshFilter[partPaths.Length];
            for (int i = 0; i < filters.Length; i++)
            {
                var child = furniture.transform.Find(partPaths[i]);
                var filter = child == null ? null : child.GetComponent<MeshFilter>();
                if (filter == null || filter.sharedMesh == null || child.GetComponent<MeshRenderer>() == null) return null;
                filters[i] = filter;
            }
            return filters;
        }

        private void Bind(Furniture furniture, MeshFilter[] filters)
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
                slot.ReplacementName = partKeys[i];
                // Leave the native terminal and display materials under game control.
                slot.ReplaceMaterial = i < paintableParts;
                slots[i] = slot;
            }
            furniture.ReplacementMeshes = slots;
            furniture.ReplacementGroups = new[] { groupName };
            furniture.Replacements = new[] { Stock };
            if (thirdPaintLabel != null)
            {
                furniture.ColorTertiaryEnabled = true;
                furniture.TertiaryColorName = thirdPaintLabel;
            }
        }

        public void Unregister()
        {
            if (database == null) return;
            foreach (var placed in PlacedFurniture()) Restore(placed);
            if (prefab != null)
            {
                foreach (var preset in presets) prefab.AltStyles.Remove(preset);
                foreach (var paint in stockPaints)
                    if (paint.Key.Replacement1 == Stock) paint.Key.Replacement1 = paint.Value;
                Restore(prefab);
            }
            ObjectDatabase.ReplacementGroup existing;
            if (database.ModdedReplacements.TryGetValue(groupName, out existing) && existing.Replacements == group.Replacements)
                database.ModdedReplacements.Remove(groupName);
            foreach (var mesh in meshes) Object.Destroy(mesh);
            meshes.Clear();
            database = null;
            prefab = null;
            source = null;
            stockPaints = null;
            group = default(ObjectDatabase.ReplacementGroup);
        }

        private void Restore(Furniture furniture)
        {
            if (furniture.ReplacementGroups == null || furniture.ReplacementGroups.Length != 1 ||
                furniture.ReplacementGroups[0] != groupName) return;
            furniture.SetReplacement(0, Stock);
            foreach (var slot in furniture.ReplacementMeshes) Object.Destroy(slot);
            furniture.ReplacementMeshes = originalSlots;
            furniture.ReplacementGroups = originalGroups;
            furniture.Replacements = originalReplacements;
            if (thirdPaintLabel != null)
            {
                furniture.ColorTertiaryEnabled = originalTrimEnabled;
                furniture.TertiaryColorName = originalTrimName;
            }
        }
    }
}
