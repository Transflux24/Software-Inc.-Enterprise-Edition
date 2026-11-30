using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Carpets
{
    public sealed class CarpetPatternsMod : ModMeta
    {
        public override string Name => "Enterprise Edition Carpet Patterns";

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class CarpetPatterns : ModBehaviour
    {
        private const int ShapeCount = 4;
        private const int StockRows = 8;
        private const int AddedRows = CarpetPatternArt.RowCount;
        private const int StockCount = ShapeCount * StockRows;
        private const int ExpandedCount = StockCount + ShapeCount * AddedRows;
        private static Vector2 StockGrid { get { return new Vector2(ShapeCount, StockRows); } }
        private static Vector2 ExpandedGrid { get { return new Vector2(ShapeCount, StockRows + AddedRows); } }

        // Column order within a carpet pattern row.
        private static readonly string[] CarpetNames =
        {
            "SquareCarpet", "RoundedCarpet", "InvRoundedCarpet", "CornerCarpet"
        };

        private readonly FurnitureStyle[] paints =
        {
            new FurnitureStyle(new Color32(205, 187, 153, 255), new Color32(108, 73, 48, 255),
                new Color32(142, 120, 94, 255), null, null),
            new FurnitureStyle(new Color32(57, 62, 69, 255), new Color32(105, 128, 148, 255),
                new Color32(71, 77, 85, 255), null, null),
            new FurnitureStyle(new Color32(111, 131, 108, 255), new Color32(222, 216, 183, 255),
                new Color32(83, 103, 86, 255), null, null),
            new FurnitureStyle(new Color32(153, 145, 137, 255), new Color32(112, 105, 100, 255),
                new Color32(183, 173, 163, 255), null, null)
        };

        private readonly Dictionary<Material, AtlasMaterials> materials = new Dictionary<Material, AtlasMaterials>();
        private Furniture[] prefabs;
        private Texture2D expandedAtlas;
        private Texture2D wovenNormals;
        private GameSettings currentCompany;
        private float nextCheck;
        private bool registrationFailed;

        public override void OnActivate()
        {
            registrationFailed = false;
            nextCheck = 0;
            Update();
        }

        public override void OnDeactivate()
        {
            if (prefabs == null) return;
            foreach (var carpet in prefabs)
            {
                if (carpet == null) continue;
                foreach (var paint in paints) carpet.AltStyles.Remove(paint);
                if (currentCompany != null && paints.Any(paint => currentCompany.GetStyles(carpet).Contains(paint)))
                {
                    var local = currentCompany.GetLocalStyles(carpet);
                    foreach (var paint in paints) local.Remove(paint);
                }
                RestoreAtlas(carpet);
            }

            foreach (var carpet in FindObjectsOfType<Furniture>())
                RestoreAtlas(carpet);

            foreach (var expanded in materials.Values)
            {
                Destroy(expanded.Standard);
                Destroy(expanded.Woven);
            }
            Destroy(expandedAtlas);
            Destroy(wovenNormals);
            materials.Clear();
            prefabs = null;
            expandedAtlas = null;
            wovenNormals = null;
            currentCompany = null;
            RefreshPicker();
        }

        private void Update()
        {
            if (registrationFailed || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 1f;

            if (prefabs == null && !Register()) return;
            var game = GameSettings.Instance;
            if (game == null || game == currentCompany || SelectorController.Instance == null ||
                !SelectorController.Instance.DoneLoading) return;
            currentCompany = game;
            foreach (var carpet in prefabs)
            {
                // A company with edited style presets has its own list.
                foreach (var paint in paints)
                    if (!game.GetStyles(carpet).Any(style => style.Match(paint)))
                        game.AddStyle(paint, carpet);
            }
        }

        private bool Register()
        {
            var database = ObjectDatabase.Instance;
            if (database == null) return false;
            var carpets = CarpetNames.Select(database.GetFurnitureComponent).ToArray();
            if (carpets.Any(carpet => carpet == null)) return false;

            var stock = carpets[0].AtlasObject?.sharedMaterial?.mainTexture as Texture2D;
            if (stock == null || !carpets.Select((carpet, column) =>
                carpet.AtlasObject != null && carpet.AtlasObject.sharedMaterial.mainTexture == stock &&
                carpet.AtlasDimensions == StockGrid && carpet.AtlasCount == StockCount &&
                carpet.AtlasSkip == ShapeCount && carpet.AtlasOff == column).All(matches => matches))
            {
                registrationFailed = true;
                Debug.LogWarning(NameForLog + "The modular carpet atlas differs from the expected vanilla layout.");
                return false;
            }

            try
            {
                expandedAtlas = ExpandAtlas(stock);
                wovenNormals = CarpetPatternArt.DrawWovenNormals();
            }
            catch (Exception error)
            {
                Destroy(expandedAtlas);
                registrationFailed = true;
                Debug.LogError(NameForLog + error.Message);
                return false;
            }

            foreach (var carpet in carpets)
            {
                var material = carpet.AtlasObject.sharedMaterial;
                if (!materials.ContainsKey(material))
                {
                    var standard = new Material(material) { mainTexture = expandedAtlas };
                    var woven = new Material(standard);
                    woven.SetTexture("_BumpMap", wovenNormals);
                    materials.Add(material, new AtlasMaterials { Standard = standard, Woven = woven });
                }
                carpet.AltStyles.AddRange(paints);
                ApplyAtlas(carpet);
            }
            prefabs = carpets;

            foreach (var carpet in FindObjectsOfType<Furniture>())
                ApplyAtlas(carpet);

            RefreshPicker();
            return true;
        }

        private const string NameForLog = "Enterprise Edition Carpet Patterns: ";

        private static Texture2D ExpandAtlas(Texture2D stock)
        {
            int addedHeight = stock.height / StockRows * AddedRows;
            var result = new Texture2D(stock.width, stock.height + addedHeight, TextureFormat.RGBA32, true)
            {
                name = "EE Modular Carpet Atlas",
                wrapMode = stock.wrapMode,
                filterMode = stock.filterMode,
                anisoLevel = stock.anisoLevel
            };

            // Append the authored rows below the stock atlas so the saved tile indices stay valid.
            var buffer = RenderTexture.GetTemporary(stock.width, stock.height, 0, RenderTextureFormat.ARGB32,
                RenderTextureReadWrite.sRGB);
            var readback = new Texture2D(stock.width, stock.height, TextureFormat.RGBA32, false);
            var previousBuffer = RenderTexture.active;
            bool previousSrgbWrite = GL.sRGBWrite;
            try
            {
                GL.sRGBWrite = buffer.sRGB;
                Graphics.Blit(stock, buffer);
                RenderTexture.active = buffer;
                readback.ReadPixels(new Rect(0, 0, stock.width, stock.height), 0, 0, false);
                var tilePixels = CarpetPatternArt.DrawRows(stock.width / ShapeCount, stock.height / StockRows);
                var stockPixels = readback.GetPixels32();
                var pixels = new Color32[stockPixels.Length + tilePixels.Length];
                Array.Copy(tilePixels, 0, pixels, 0, tilePixels.Length);
                Array.Copy(stockPixels, 0, pixels, tilePixels.Length, stockPixels.Length);
                result.SetPixels32(pixels);
                result.Apply(true, true);
                return result;
            }
            catch
            {
                Destroy(result);
                throw;
            }
            finally
            {
                GL.sRGBWrite = previousSrgbWrite;
                RenderTexture.active = previousBuffer;
                RenderTexture.ReleaseTemporary(buffer);
                Destroy(readback);
            }
        }

        private void ApplyAtlas(Furniture carpet)
        {
            AtlasMaterials expanded;
            if (carpet.Type != "Carpet" || carpet.AtlasObject == null ||
                Array.IndexOf(CarpetNames, carpet.name) < 0 ||
                !materials.TryGetValue(carpet.AtlasObject.sharedMaterial, out expanded)) return;

            carpet.AtlasObject.sharedMaterial = expanded.Standard;
            SetGrid(carpet, ExpandedGrid, ExpandedCount, carpet.AtlasIndex);
            var surface = carpet.gameObject.AddComponent<CarpetPatternSurface>();
            surface.Rug = carpet;
            surface.Standard = expanded.Standard;
            surface.Woven = expanded.Woven;
            surface.FirstAddedTile = StockCount;
            surface.Refresh();
        }

        private void RestoreAtlas(Furniture carpet)
        {
            if (carpet.Type != "Carpet" || carpet.AtlasObject == null) return;
            var material = carpet.AtlasObject.sharedMaterial;
            var entry = materials.FirstOrDefault(pair => pair.Value.Standard == material || pair.Value.Woven == material);
            if (entry.Key == null) return;

            var surface = carpet.GetComponent<CarpetPatternSurface>();
            if (surface != null)
            {
                surface.enabled = false;
                Destroy(surface);
            }
            carpet.AtlasObject.sharedMaterial = entry.Key;
            int index = carpet.AtlasIndex < StockCount ? carpet.AtlasIndex : carpet.AtlasOff;
            SetGrid(carpet, StockGrid, StockCount, index);
        }

        private static void SetGrid(Furniture carpet, Vector2 grid, int count, int index)
        {
            carpet.AtlasDimensions = grid;
            carpet.AtlasCount = count;
            // Force a new UV offset even if the numeric tile index is unchanged.
            if (index >= 0)
            {
                carpet.AtlasIndex = -1;
                carpet.AtlasIndex = index;
            }
        }

        private static void RefreshPicker()
        {
            var picker = MaterialPreviewer.Instance;
            if (picker != null && picker.gameObject.activeInHierarchy &&
                picker.CurrentPrefab != null && Array.IndexOf(CarpetNames, picker.CurrentPrefab.name) >= 0)
                picker.RefreshAtlas();
        }

        private sealed class AtlasMaterials
        {
            public Material Standard;
            public Material Woven;
        }
    }

    // The stock normal map has raised shapes that do not follow the new woven surfaces.
    public sealed class CarpetPatternSurface : MonoBehaviour
    {
        public Furniture Rug;
        public Material Standard;
        public Material Woven;
        public int FirstAddedTile;

        private int lastTile = int.MinValue;

        private void LateUpdate()
        {
            Refresh();
        }

        internal void Refresh()
        {
            if (Rug == null || Rug.AtlasIndex == lastTile) return;
            lastTile = Rug.AtlasIndex;
            Rug.AtlasObject.sharedMaterial = lastTile >= FirstAddedTile ? Woven : Standard;
        }
    }
}
