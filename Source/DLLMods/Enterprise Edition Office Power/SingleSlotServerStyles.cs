using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

namespace EnterpriseEdition.Office
{
    internal sealed class SingleSlotServerStyles
    {
        private const string ServerId = "Server";
        private const string ChassisName = "SmallServer (1)";
        private const string AssetGroup = "EE_ServerHousingAssets";
        private const string StyleGroup = "EE_SingleSlotServerStyles";
        private const string Stock = "Stock";
        private const string NativeShell = "NativeServerShell";
        private const string PaintedShell = "PaintedServerShell";
        private const float HardwareFaceClearance = .004f;

        private readonly FurnitureStyle[] presets =
        {
            new FurnitureStyle(new Color32(207, 193, 166, 255), Color.white, Color.white, "UprightTabletopServer", null),
            new FurnitureStyle(new Color32(195, 180, 154, 255), Color.white, Color.white, "DriveTrayServer", null),
            new FurnitureStyle(new Color32(61, 71, 74, 255), new Color32(135, 146, 141, 255), Color.white, "LouveredTowerServer", null)
        };
        private readonly List<Mesh> ownedMeshes = new List<Mesh>();
        private ObjectDatabase database;
        private List<ObjectDatabase.ReplacementObject> registeredAssets;
        private Furniture stockPrefab;
        private Furniture prefab;
        private GameObject prefabRoot;
        private Material paintedMaterial;
        private Mesh emptyShell;

        public void Register(ObjectDatabase current)
        {
            ObjectDatabase.ReplacementGroup assets;
            if (current == null || !current.GetReplacementGroup(AssetGroup, out assets))
            {
                Unregister();
                return;
            }
            var server = current.GetFurnitureComponent(ServerId);
            if (server == prefab && database == current && prefab != null && registeredAssets == assets.Replacements) return;
            Unregister();

            server = current.GetFurnitureComponent(ServerId);
            ObjectDatabase.ReplacementGroup existing;
            if (server == null || server.GetComponent<Server>() == null || HasReplacements(server) ||
                current.GetReplacementGroup(StyleGroup, out existing)) return;

            var chassis = FindChassis(server);
            var nativeRenderer = chassis == null ? null : chassis.GetComponent<MeshRenderer>();
            if (nativeRenderer == null || server.Colorable.Contains(nativeRenderer)) return;

            var authored = new ObjectDatabase.ReplacementObject[presets.Length];
            for (int i = 0; i < presets.Length; i++)
            {
                if (!assets.GetReplacement(presets[i].Replacement1, out authored[i]) ||
                    authored[i].Keys.Count == 0 || authored[i].Keys[0].Key != "Housing" || authored[i].Keys[0].Mesh == null) return;
            }

            database = current;
            registeredAssets = assets.Replacements;
            stockPrefab = server;
            // The stock entry is a prefab asset. Its new render child must live on a persistent instance.
            prefabRoot = new GameObject("Enterprise Edition single-slot server template");
            prefabRoot.SetActive(false);
            Object.DontDestroyOnLoad(prefabRoot);
            var template = Object.Instantiate(server.gameObject, prefabRoot.transform, false);
            template.name = ServerId;
            prefab = template.GetComponent<Furniture>();
            paintedMaterial = authored[0].Material;
            emptyShell = new Mesh { name = "Hidden server shell" };
            ownedMeshes.Add(emptyShell);
            var choices = new List<ObjectDatabase.ReplacementObject>
            {
                MakeChoice(Stock, chassis.sharedMesh, emptyShell, nativeRenderer.sharedMaterial, prefab.Thumbnail)
            };
            for (int i = 0; i < authored.Length; i++)
            {
                var fitted = FitShell(authored[i].Keys[0].Mesh, chassis.sharedMesh.bounds, presets[i].Replacement1 == "LouveredTowerServer");
                ownedMeshes.Add(fitted);
                choices.Add(MakeChoice(authored[i].Name, emptyShell, fitted, authored[i].Material, authored[i].Thumbnail));
            }
            database.ModdedReplacements.Add(StyleGroup, new ObjectDatabase.ReplacementGroup
            {
                Name = StyleGroup,
                Replacements = choices
            });
            Bind(prefab, FindChassis(prefab));
            prefab.AltStyles.AddRange(presets);
            ReplaceCatalogEntry(stockPrefab, prefab);
            foreach (var installed in Object.FindObjectsOfType<Furniture>())
            {
                if (installed != prefab && installed.name == ServerId && !HasReplacements(installed))
                {
                    var installedChassis = FindChassis(installed);
                    if (installedChassis != null) Bind(installed, installedChassis);
                }
            }
        }

        private void ReplaceCatalogEntry(Furniture from, Furniture to)
        {
            database.RemoveFurniture(from.gameObject);
            database.AddFurniture(to.gameObject);
            var hud = HUD.Instance;
            if (hud == null) return;
            hud.RemoveFurnitureButton(from.gameObject);
            hud.AddFurnitureButton(to.gameObject);
            hud.UpdateFurnitureButtons();
        }

        private static bool HasReplacements(Furniture item) => item.ReplacementGroups != null && item.ReplacementGroups.Length != 0;

        private static MeshFilter FindChassis(Furniture item) => Array.Find(item.GetComponentsInChildren<MeshFilter>(true),
            filter => filter.name == ChassisName && filter.sharedMesh != null && filter.GetComponent<LODFurn>() == null);

        private static Mesh FitShell(Mesh source, Bounds target, bool layTowerOnSide)
        {
            // Fit the authored shell behind the stock hardware face. The tower lies flat in the single-slot chassis.
            var rotation = layTowerOnSide ? Quaternion.Euler(0, 0, 90) : Quaternion.identity;
            var sourceBounds = source.bounds;
            var rotatedSize = layTowerOnSide ? new Vector3(sourceBounds.size.y, sourceBounds.size.x, sourceBounds.size.z) : sourceBounds.size;
            target.SetMinMax(target.min, target.max - Vector3.forward * HardwareFaceClearance);
            var scale = new Vector3(target.size.x / rotatedSize.x, target.size.y / rotatedSize.y, target.size.z / rotatedSize.z);
            var transform = Matrix4x4.TRS(target.center, Quaternion.identity, scale) * Matrix4x4.Rotate(rotation) *
                Matrix4x4.Translate(-sourceBounds.center);
            var fitted = new Mesh { name = source.name + " (single-slot shell)" };
            fitted.CombineMeshes(new[] { new CombineInstance { mesh = source, transform = transform } });
            return fitted;
        }

        private static ObjectDatabase.ReplacementObject MakeChoice(string name, Mesh nativeMesh, Mesh paintedMesh,
            Material material, Sprite thumbnail) => new ObjectDatabase.ReplacementObject
        {
            Name = name,
            Material = material,
            Thumbnail = thumbnail,
            Keys = new List<ObjectDatabase.ReplacementKey>
            {
                new ObjectDatabase.ReplacementKey { Key = NativeShell, Mesh = nativeMesh },
                new ObjectDatabase.ReplacementKey { Key = PaintedShell, Mesh = paintedMesh }
            }
        };

        private void Bind(Furniture item, MeshFilter chassis)
        {
            // Keep the native tint and hardware face on their existing renderers. Only the alternate shell uses furniture paint.
            var painted = new GameObject(PaintedShell);
            painted.transform.SetParent(chassis.transform, false);
            var filter = painted.AddComponent<MeshFilter>();
            filter.sharedMesh = emptyShell;
            var renderer = painted.AddComponent<MeshRenderer>();
            var nativeRenderer = chassis.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = paintedMaterial;
            renderer.shadowCastingMode = nativeRenderer.shadowCastingMode;
            renderer.receiveShadows = nativeRenderer.receiveShadows;
            item.gameObject.AddComponent<SingleSlotServerShell>().Bind(item, chassis, filter, nativeRenderer, renderer,
                StyleGroup, Stock, NativeShell, PaintedShell);
        }

        public void Unregister()
        {
            if (ReferenceEquals(database, null)) return;
            foreach (var shell in Object.FindObjectsOfType<SingleSlotServerShell>())
                if (prefab == null || shell.gameObject != prefab.gameObject) shell.Unbind();
            if (database != null)
            {
                if (prefab != null && stockPrefab != null && database.GetFurnitureComponent(ServerId) == prefab)
                    ReplaceCatalogEntry(prefab, stockPrefab);
                database.ModdedReplacements.Remove(StyleGroup);
            }
            Object.Destroy(prefabRoot);
            foreach (var mesh in ownedMeshes) Object.Destroy(mesh);
            ownedMeshes.Clear();
            database = null;
            registeredAssets = null;
            stockPrefab = null;
            prefab = null;
            prefabRoot = null;
        }
    }

    public sealed class SingleSlotServerShell : MonoBehaviour
    {
        [SerializeField] private Furniture item;
        [SerializeField] private ReplacementMesh nativeSlot;
        [SerializeField] private ReplacementMesh paintSlot;
        [SerializeField] private bool primaryEnabled;
        [SerializeField] private bool secondaryEnabled;
        [SerializeField] private bool tertiaryEnabled;
        [SerializeField] private bool primaryForced;
        [SerializeField] private bool secondaryForced;
        [SerializeField] private bool tertiaryForced;

        internal void Bind(Furniture target, MeshFilter nativeFilter, MeshFilter paintFilter, MeshRenderer nativeRenderer,
            MeshRenderer paintRenderer, string group, string stock, string nativeShell, string paintedShell)
        {
            item = target;
            nativeSlot = MakeSlot(nativeFilter, nativeRenderer, nativeShell, replaceMaterial: false);
            paintSlot = MakeSlot(paintFilter, paintRenderer, paintedShell, replaceMaterial: true);
            primaryEnabled = item.ColorPrimaryEnabled;
            secondaryEnabled = item.ColorSecondaryEnabled;
            tertiaryEnabled = item.ColorTertiaryEnabled;
            primaryForced = item.ForceColorPrimary;
            secondaryForced = item.ForceColorSecondary;
            tertiaryForced = item.ForceColorTertiary;
            item.ColorPrimaryEnabled = item.ColorSecondaryEnabled = item.ColorTertiaryEnabled = true;
            item.ForceColorPrimary = item.ForceColorSecondary = item.ForceColorTertiary = false;
            item.Colorable.Add(paintRenderer);
            item.ReplacementGroups = new[] { group };
            item.Replacements = new[] { stock };
            item.ReplacementMeshes = new[] { nativeSlot, paintSlot };
        }

        internal void Unbind()
        {
            if (item == null) return;
            item.SetReplacement(0, "Stock");
            item.Colorable.Remove(paintSlot.MR);
            item.ColorPrimaryEnabled = primaryEnabled;
            item.ColorSecondaryEnabled = secondaryEnabled;
            item.ColorTertiaryEnabled = tertiaryEnabled;
            item.ForceColorPrimary = primaryForced;
            item.ForceColorSecondary = secondaryForced;
            item.ForceColorTertiary = tertiaryForced;
            item.ReplacementGroups = Array.Empty<string>();
            item.Replacements = Array.Empty<string>();
            item.ReplacementMeshes = Array.Empty<ReplacementMesh>();
            Destroy(nativeSlot);
            Destroy(paintSlot.gameObject);
            item = null;
            Destroy(this);
        }

        private static ReplacementMesh MakeSlot(MeshFilter filter, MeshRenderer renderer, string name, bool replaceMaterial)
        {
            var slot = filter.gameObject.AddComponent<ReplacementMesh>();
            slot.MF = filter;
            slot.MR = renderer;
            slot.ReplacementName = name;
            slot.ReplaceMaterial = replaceMaterial;
            return slot;
        }
    }
}
