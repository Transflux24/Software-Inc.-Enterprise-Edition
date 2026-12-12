using System.Collections.Generic;
using UnityEngine;

namespace EnterpriseEdition.Office
{
    public sealed class OfficePowerMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Office Power"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class OfficePowerBehaviour : ModBehaviour
    {
        private float nextRegistrationTime;
        private Furniture hiddenHolo;
        private HUD hiddenHoloHud;
        private bool holoWasDeprecated;
        private readonly SingleSlotServerStyles singleSlotServerStyles = new SingleSlotServerStyles();
        private readonly ServerHousingStyle[] serverStyles =
        {
            new ServerHousingStyle("Small Server", "SmallServer", "EE_SmallServerStyles", "UprightTabletopServer",
                new Color32(207, 193, 166, 255), Color.white, Color.white),
            new ServerHousingStyle("Medium Server", "MediumServer", "EE_MediumServerStyles", "DriveTrayServer",
                new Color32(195, 180, 154, 255), Color.white, Color.white),
            new ServerHousingStyle("Tower Server", "MediumServer", "EE_TowerServerStyles", "LouveredTowerServer",
                new Color32(61, 71, 74, 255), new Color32(135, 146, 141, 255), Color.white),
            new ServerHousingStyle("Server Rack", "LargeServer", "EE_ServerRackStyles", "OpenFrameServerRack",
                new Color32(84, 94, 100, 255), new Color32(57, 69, 77, 255), new Color32(169, 132, 84, 255)),
            new ServerHousingStyle("Big Server Rack", "BigServerMesh", "EE_BigServerRackStyles", "DualBayServerCabinet",
                new Color32(172, 181, 182, 255), new Color32(70, 98, 106, 255), new Color32(179, 136, 85, 255))
        };

        public override void OnActivate()
        {
            WorkstationPower.Enabled = true;
            WorkstationPower.RegisterTowers();
            UpdateHoloCatalog();
            OfficeMaterials.Register();
            OfficeMaterials.UpdatePlacedScreens(true);
            LegacyOfficePaint.RegisterPrefabs();
            RegisterServerStyles();
            foreach (Furniture piece in Object.FindObjectsOfType<Furniture>())
            {
                LegacyOfficePaint.RestoreDefaults(piece);
            }
        }

        public override void OnDeactivate()
        {
            WorkstationPower.Enabled = false;
            RestoreHoloCatalog();
            OfficeMaterials.Restore();
            singleSlotServerStyles.Unregister();
            foreach (ServerHousingStyle style in serverStyles)
            {
                style.Unregister();
            }
        }

        private void Update()
        {
            if (Time.unscaledTime >= nextRegistrationTime)
            {
                WorkstationPower.RegisterTowers();
                UpdateHoloCatalog();
                OfficeMaterials.Register();
                LegacyOfficePaint.RegisterPrefabs();
                RegisterServerStyles();
                nextRegistrationTime = Time.unscaledTime + 1f;
            }
        }

        private void RegisterServerStyles()
        {
            ObjectDatabase database = ObjectDatabase.Instance;
            singleSlotServerStyles.Register(database);
            foreach (ServerHousingStyle style in serverStyles)
            {
                style.Register(database);
            }
        }

        private void UpdateHoloCatalog()
        {
            ObjectDatabase database = ObjectDatabase.Instance;
            GameSettings game = GameSettings.Instance;
            Furniture replacement = database == null ? null : database.GetFurnitureComponent(WorkstationPower.Tower2030);
            if (game == null || !game.AllowModdedFurniture || replacement == null || replacement.Type != "Computer")
            {
                RestoreHoloCatalog();
                return;
            }

            Furniture holo = database.GetFurnitureComponent("HoloComputer");
            if (holo != null && holo != hiddenHolo)
            {
                RestoreHoloCatalog();
                hiddenHolo = holo;
                holoWasDeprecated = holo.Deprecated;
                holo.Deprecated = true;
            }
            HUD hud = HUD.Instance;
            if (hiddenHolo != null && hud != null && hud != hiddenHoloHud)
            {
                hud.RemoveFurnitureButton(hiddenHolo.gameObject);
                hiddenHoloHud = hud;
            }
        }

        private void RestoreHoloCatalog()
        {
            if (hiddenHolo != null)
            {
                hiddenHolo.Deprecated = holoWasDeprecated;
                if (!holoWasDeprecated && hiddenHoloHud != null && hiddenHoloHud == HUD.Instance)
                {
                    hiddenHoloHud.AddFurnitureButton(hiddenHolo.gameObject);
                    hiddenHoloHud.UpdateFurnitureButtons();
                }
            }
            hiddenHolo = null;
            hiddenHoloHud = null;
        }
    }

    internal sealed class ServerHousingStyle
    {
        private const string AssetGroup = "EE_ServerHousingAssets";
        private const string Housing = "Housing";
        private const string Stock = "Stock";
        private readonly string furnitureName;
        private readonly string rendererName;
        private readonly string styleGroup;
        private readonly string styleName;
        private readonly FurnitureStyle preset;
        private ObjectDatabase database;
        private Furniture prefab;
        private Mesh sourceMesh;
        private Mesh housingMesh;
        private ReplacementMesh slot;
        private string[] originalGroups;
        private string[] originalReplacements;
        private ReplacementMesh[] originalSlots;

        public ServerHousingStyle(string furnitureName, string rendererName, string styleGroup, string styleName,
            Color primary, Color secondary, Color tertiary)
        {
            this.furnitureName = furnitureName;
            this.rendererName = rendererName;
            this.styleGroup = styleGroup;
            this.styleName = styleName;
            preset = new FurnitureStyle(primary, secondary, tertiary, styleName, null);
        }

        public void Register(ObjectDatabase current)
        {
            ObjectDatabase.ReplacementGroup assets;
            ObjectDatabase.ReplacementObject authored;
            if (current == null || !current.GetReplacementGroup(AssetGroup, out assets) ||
                !assets.GetReplacement(styleName, out authored) || authored.Keys[0].Mesh == null)
            {
                Unregister();
                return;
            }

            if (database == current && sourceMesh == authored.Keys[0].Mesh)
            {
                return;
            }
            Unregister();
            Furniture original = current.GetFurnitureComponent(furnitureName);
            if (original == null || (original.ReplacementGroups != null && original.ReplacementGroups.Length != 0))
            {
                return;
            }
            MeshFilter filter = System.Array.Find(original.GetComponentsInChildren<MeshFilter>(true),
                item => item.name == rendererName && item.sharedMesh != null);
            if (filter == null)
            {
                return;
            }
            MeshRenderer renderer = filter.GetComponent<MeshRenderer>();
            if (renderer == null)
            {
                return;
            }
            LODFurn lod = filter.GetComponent<LODFurn>();
            // The stock prefabs share one material and one mesh transform across their LODs.
            // Leave the stock render path alone if a game update changes that arrangement.
            if (lod != null && (lod.OverrideTransform || (lod.OverrideMaterial &&
                (lod.Mat0 != renderer.sharedMaterial || lod.Mat1 != lod.Mat0 || lod.Mat2 != lod.Mat0))))
            {
                return;
            }

            database = current;
            prefab = original;
            sourceMesh = authored.Keys[0].Mesh;
            originalGroups = prefab.ReplacementGroups;
            originalReplacements = prefab.Replacements;
            originalSlots = prefab.ReplacementMeshes;

            // The export is in furniture coordinates. Stock child renderers have their own scale and rotation.
            housingMesh = new Mesh { name = sourceMesh.name + " (server body)" };
            housingMesh.CombineMeshes(new[] { new CombineInstance
            {
                mesh = sourceMesh,
                transform = filter.transform.worldToLocalMatrix * prefab.transform.localToWorldMatrix
            } });
            authored.Keys = new List<ObjectDatabase.ReplacementKey>
            {
                new ObjectDatabase.ReplacementKey { Key = Housing, Mesh = housingMesh, LOD1 = housingMesh, LOD2 = housingMesh }
            };
            var stock = new ObjectDatabase.ReplacementObject
            {
                Name = Stock,
                Material = renderer.sharedMaterial,
                Thumbnail = prefab.Thumbnail,
                Keys = new List<ObjectDatabase.ReplacementKey>
                {
                    new ObjectDatabase.ReplacementKey
                    {
                        Key = Housing,
                        Mesh = lod == null ? filter.sharedMesh : lod.LOD0,
                        LOD1 = lod == null ? null : lod.LOD1,
                        LOD2 = lod == null ? null : lod.LOD2
                    }
                }
            };
            slot = filter.gameObject.AddComponent<ReplacementMesh>();
            slot.MF = filter;
            slot.MR = renderer;
            slot.LOD = lod;
            slot.HasLOD = lod != null;
            slot.ReplacementName = Housing;
            database.ModdedReplacements[styleGroup] = new ObjectDatabase.ReplacementGroup
            {
                Name = styleGroup,
                Replacements = new List<ObjectDatabase.ReplacementObject> { stock, authored }
            };
            prefab.ReplacementMeshes = new[] { slot };
            prefab.ReplacementGroups = new[] { styleGroup };
            prefab.Replacements = new[] { Stock };
            prefab.AltStyles.Add(preset);
        }

        public void Unregister()
        {
            if (prefab == null)
            {
                return;
            }
            foreach (Furniture piece in Object.FindObjectsOfType<Furniture>())
            {
                if (piece.name == furnitureName && piece.GetReplacement(0) == styleName)
                {
                    piece.SetReplacement(0, Stock);
                }
            }
            prefab.AltStyles.Remove(preset);
            prefab.ReplacementGroups = originalGroups;
            prefab.Replacements = originalReplacements;
            prefab.ReplacementMeshes = originalSlots;
            database.ModdedReplacements.Remove(styleGroup);
            Object.Destroy(slot);
            Object.Destroy(housingMesh);
            sourceMesh = null;
            housingMesh = null;
            prefab = null;
            database = null;
        }
    }

    public sealed class LegacyOfficePaint : MonoBehaviour
    {
        // These items have no image atlas. The native atlas index survives both save and blueprint serialization.
        private const int PaintVersion = 1;

        public static void RegisterPrefabs()
        {
            if (ObjectDatabase.Instance == null)
            {
                return;
            }

            foreach (Furniture prefab in ObjectDatabase.Instance.GetAllFurnitureComponents())
            {
                if (UsesPaintVersion(prefab) && prefab.GetComponent<LegacyOfficePaint>() == null)
                {
                    prefab.AtlasIndex = PaintVersion;
                    prefab.gameObject.AddComponent<LegacyOfficePaint>();
                }
            }
        }

        private void Start()
        {
            RestoreDefaults(GetComponent<Furniture>());
            Destroy(this);
        }

        public static void RestoreDefaults(Furniture piece)
        {
            if (piece == null || piece.isTemporary || piece.Parent == null ||
                !UsesPaintVersion(piece) || piece.AtlasIndex == PaintVersion)
            {
                return;
            }

            if (piece.Deserialized || piece.DisableInitColor)
            {
                piece.ColorPrimary = piece.ColorPrimaryDefault;
                if (piece.ColorSecondaryEnabled)
                {
                    piece.ColorSecondary = piece.ColorSecondaryDefault;
                }
            }
            piece.AtlasIndex = PaintVersion;
        }

        private static bool UsesPaintVersion(Furniture piece)
        {
            return piece.name.StartsWith("EE_") && piece.AtlasObject == null && piece.AtlasOff == PaintVersion;
        }
    }

    internal static class OfficeMaterials
    {
        private static readonly Dictionary<string, ScreenBinding> Bindings = new Dictionary<string, ScreenBinding>();

        public static void Register()
        {
            ObjectDatabase database = ObjectDatabase.Instance;
            if (database == null)
            {
                return;
            }

            Bind(database, "EE_EarlyTerminal", "Old Computer", true);
            Bind(database, "EE_OfficeDesktop90s", "90s Computer", true);
            Bind(database, "EE_OfficeLaptop1995", "Laptop", false);
            OfficeMonitorScreen.Register(database);
            OfficeClockHands.Register(database);
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeDesktop90s"), "Desktop90sShell", "EE_90sAquaPlastic");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeLaptop1995"), "Laptop1995TrimShell", "EE_ClamshellClearPlastic");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeMouse2000"), "Mouse2000Rim", "EE_OvalMousePlastic");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeTowerRGB"), "RgbTowerGlazing", "EE_RGBShowcaseGlass");
            SetTransparentShell(database.GetFurnitureComponent("EE_CubicleWall"), "CubicleGlazing", "EE_CubicleFrostedGlass");
            SetTransparentShell(database.GetFurnitureComponent("EE_SlimRailWhiteboard"), "WhiteboardGlazing", "EE_WhiteboardFrostedGlass");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeWallClock"), "OfficeClockGlazing", "EE_WhiteboardFrostedGlass");
        }

        private static void SetTransparentShell(Furniture prefab, string replacementName, string materialName)
        {
            if (prefab == null)
            {
                return;
            }
            foreach (ReplacementMesh part in prefab.ReplacementMeshes)
            {
                if (part.ReplacementName == replacementName)
                {
                    Material material = part.MR.sharedMaterial;
                    int transparent = (int)UnityEngine.Rendering.RenderQueue.Transparent;
                    if (material != null && material.name == materialName && material.renderQueue != transparent)
                    {
                        // The furniture material format sets blend factors but cannot set the queue.
                        material.renderQueue = transparent;
                    }
                    return;
                }
            }
        }

        private static void Bind(ObjectDatabase database, string id, string stockId, bool useStockGlass)
        {
            Furniture prefab = database.GetFurnitureComponent(id);
            ScreenBinding previous;
            if (prefab == null || prefab.TheScreen == null ||
                (Bindings.TryGetValue(id, out previous) && previous.Prefab == prefab))
            {
                return;
            }

            Furniture stock = database.GetFurnitureComponent(stockId);
            if (stock == null || stock.TheScreen == null || stock.OnMat == null ||
                (useStockGlass && stock.OffMat == null))
            {
                return;
            }

            MeshFilter panel = prefab.TheScreen.GetComponent<MeshFilter>();
            MeshFilter reference = stock.TheScreen.GetComponent<MeshFilter>();
            if (panel == null || panel.sharedMesh == null || reference == null ||
                reference.sharedMesh == null || !reference.sharedMesh.isReadable)
            {
                return;
            }

            Mesh desktopMesh = CreateDesktopMesh(panel.sharedMesh, reference.sharedMesh, 0f);
            if (desktopMesh == null)
            {
                return;
            }

            var binding = new ScreenBinding(prefab, panel.sharedMesh, desktopMesh, stock.OnMat,
                                            useStockGlass ? stock.OffMat : prefab.OffMat);
            Bindings[id] = binding;
            binding.Apply(prefab, true);
        }

        internal static Mesh CreateDesktopMesh(Mesh panel, Mesh reference, float aspect)
        {
            Vector2 minimum = Vector2.one;
            Vector2 maximum = Vector2.zero;
            foreach (Vector2 coordinate in reference.uv)
            {
                minimum = Vector2.Min(minimum, coordinate);
                maximum = Vector2.Max(maximum, coordinate);
            }
            Vector2 span = maximum - minimum;
            if (span.x <= 0f || span.y <= 0f)
            {
                return null;
            }

            // Crop around the center of the installed desktop tile for panels with a new aspect ratio.
            Vector3 referenceSize = reference.bounds.size;
            if (aspect > 0f && referenceSize.x > 0f && referenceSize.y > 0f)
            {
                float referenceAspect = referenceSize.x / referenceSize.y;
                Vector2 cropped = new Vector2(span.x * Mathf.Min(1f, aspect / referenceAspect),
                                              span.y * Mathf.Min(1f, referenceAspect / aspect));
                minimum += (span - cropped) / 2f;
                span = cropped;
            }

            Mesh desktopMesh = Object.Instantiate(panel);
            Vector2[] coordinates = desktopMesh.uv;
            for (int index = 0; index < coordinates.Length; index++)
            {
                coordinates[index] = minimum + Vector2.Scale(coordinates[index], span);
            }
            desktopMesh.uv = coordinates;
            return desktopMesh;
        }

        public static void UpdatePlacedScreens(bool useStock)
        {
            foreach (Furniture item in Object.FindObjectsOfType<Furniture>())
            {
                ScreenBinding binding;
                if (Bindings.TryGetValue(item.name, out binding) && item.TheScreen != null)
                {
                    binding.Apply(item, useStock);
                }
                OfficeMonitorScreen.Apply(item, useStock);
            }
        }

        public static void Restore()
        {
            UpdatePlacedScreens(false);
            OfficeMonitorScreen.Clear();
            foreach (ScreenBinding binding in Bindings.Values)
            {
                if (binding.Prefab != null)
                {
                    binding.Apply(binding.Prefab, false);
                }
                Object.Destroy(binding.DesktopMesh);
            }
            Bindings.Clear();
        }

        private sealed class ScreenBinding
        {
            public readonly Furniture Prefab;
            public readonly Mesh DesktopMesh;
            private readonly Mesh originalMesh;
            private readonly Material originalOn;
            private readonly Material originalOff;
            private readonly Material stockOn;
            private readonly Material off;

            public ScreenBinding(Furniture prefab, Mesh originalMesh, Mesh desktopMesh, Material stockOn, Material off)
            {
                Prefab = prefab;
                DesktopMesh = desktopMesh;
                this.originalMesh = originalMesh;
                originalOn = prefab.OnMat;
                originalOff = prefab.OffMat;
                this.stockOn = stockOn;
                this.off = off;
            }

            public void Apply(Furniture item, bool useStock)
            {
                item.TheScreen.GetComponent<MeshFilter>().sharedMesh = useStock ? DesktopMesh : originalMesh;
                item.OnMat = useStock ? stockOn : originalOn;
                item.OffMat = useStock ? off : originalOff;
                item.TheScreen.sharedMaterial = item.IsOn ? item.OnMat : item.OffMat;
            }
        }
    }

    public sealed class OfficeClockHands : MonoBehaviour
    {
        private const string ClockId = "EE_OfficeWallClock";
        private static readonly int ClockHour = Shader.PropertyToID("_Rot");
        private static readonly int ClockMinute = Shader.PropertyToID("_Rot2");

        private Transform hourHand;
        private Transform minuteHand;

        internal static void Register(ObjectDatabase database)
        {
            Furniture prefab = database.GetFurnitureComponent(ClockId);
            if (prefab == null || prefab.GetComponent<OfficeClockHands>() != null)
            {
                return;
            }
            prefab.gameObject.AddComponent<OfficeClockHands>();
            foreach (Furniture item in Object.FindObjectsOfType<Furniture>())
            {
                if (item.name == ClockId && item.GetComponent<OfficeClockHands>() == null)
                {
                    item.gameObject.AddComponent<OfficeClockHands>();
                }
            }
        }

        private void Awake()
        {
            hourHand = transform.Find("OfficeClockHourHand");
            minuteHand = transform.Find("OfficeClockMinuteHand");
        }

        private void LateUpdate()
        {
            TimeOfDay time = TimeOfDay.Instance;
            if (!WorkstationPower.Enabled || time == null || time.ClockMat == null ||
                hourHand == null || minuteHand == null)
            {
                return;
            }

            // Use the displayed angles from the stock dial, including when time jumps or is paused.
            hourHand.localRotation = Quaternion.AngleAxis(360f * time.ClockMat.GetFloat(ClockHour), Vector3.forward);
            minuteHand.localRotation = Quaternion.AngleAxis(360f * time.ClockMat.GetFloat(ClockMinute), Vector3.forward);
        }
    }

    public sealed class OfficeMonitorScreen : MonoBehaviour
    {
        private const string CrtStyle = "FlatCRT2000";
        private const string PortraitStyle = "PortraitLCD2000";
        private const string StackedStyle = "StackedDualDisplay2030";
        private const string DualWidescreenStyle = "DualWidescreensRGB";
        private const string SilverPortraitPairStyle = "SilverPortraitPair2000";
        private const string UpperPanelKey = "Monitor2030Upper";
        private static readonly Dictionary<string, MonitorBinding> Bindings = new Dictionary<string, MonitorBinding>();

        private Furniture monitor;
        private MeshFilter panel;
        private MeshRenderer upperPanel;
        private BoxCollider selection;

        public static void Register(ObjectDatabase database)
        {
            RegisterFamily(database, "EE_OfficeLaptop2000", "EE_OfficeLaptopStyles2000", "Laptop2000Panel",
                           "WidescreenLaptop2000", "Laptop");
            RegisterFamily(database, "EE_OfficeLaptop2015", "EE_OfficeLaptopStyles2015", "Laptop2015Panel",
                           "BusinessUltrabookRGB", "RGB Computer");
            RegisterFamily(database, "EE_OfficeLaptop2030", "EE_OfficeLaptopStyles2030", "Laptop2030Panel",
                           "TallScreenUltrathin2030", "RGB Computer");
            RegisterFamily(database, "EE_OfficeMonitor2000", "EE_OfficeMonitorStyles2000", "Monitor2000Panel",
                           "OfficeLCD2000", "Modern Computer");
            RegisterFamily(database, "EE_OfficeMonitorRGB", "EE_OfficeMonitorStylesRGB", "MonitorRGBPanel",
                           "WidescreenRGB", "RGB Computer");
            RegisterFamily(database, "EE_OfficeMonitor2030", "EE_OfficeMonitorStyles2030", "Monitor2030Panel",
                           StackedStyle, "RGB Computer");
        }

        private static void RegisterFamily(ObjectDatabase database, string id, string groupName, string panelKey,
                                           string defaultStyle, string stockId)
        {
            Furniture prefab = database.GetFurnitureComponent(id);
            MonitorBinding previous;
            ObjectDatabase.ReplacementGroup group;
            if (prefab == null || prefab.TheScreen == null ||
                (Bindings.TryGetValue(id, out previous) && previous.Prefab == prefab) ||
                !database.GetReplacementGroup(groupName, out group))
            {
                return;
            }
            Furniture stock = database.GetFurnitureComponent(stockId);
            if (stock == null || stock.TheScreen == null || stock.OnMat == null)
            {
                return;
            }
            MeshFilter reference = stock.TheScreen.GetComponent<MeshFilter>();
            if (reference == null || reference.sharedMesh == null || !reference.sharedMesh.isReadable)
            {
                return;
            }

            Furniture crt = database.GetFurnitureComponent("90s Computer");
            Material crtOff = crt == null ? prefab.OffMat : crt.OffMat;
            MeshRenderer upper = FindUpperPanel(prefab);
            Furniture tv = upper != null ? database.GetFurnitureComponent("TV") : null;
            // The TV presentation occupies the full texture, which matches the upper panel's authored UVs.
            var binding = new MonitorBinding(prefab, defaultStyle, stock.OnMat, crtOff,
                tv != null ? tv.OnMat : null, upper != null ? upper.sharedMaterial : null);
            foreach (var style in group.Replacements)
            {
                bool portraitPair = style.Name == SilverPortraitPairStyle;
                if (portraitPair || style.Name == DualWidescreenStyle)
                {
                    string bodyKey = portraitPair ? "Monitor2000Body" : "MonitorRGBBody";
                    foreach (var part in style.Keys)
                    {
                        if (part.Key == bodyKey)
                        {
                            Bounds bounds = part.Mesh.bounds;
                            bounds.Expand(.008f);
                            binding.DualSelection = bounds;
                            binding.DualStyle = style.Name;
                            break;
                        }
                    }
                }
                foreach (var part in style.Keys)
                {
                    if (part.Key != panelKey)
                    {
                        continue;
                    }
                    // Keep the whole RGB desktop visible on the ultrawide. The 2000 portrait has its own artwork.
                    float aspect = style.Name == CrtStyle || portraitPair ? 4f / 3f :
                        style.Name == "AluminumLCD2000" ? 16f / 10f : 0f;
                    Mesh desktop = style.Name == PortraitStyle ? null :
                        OfficeMaterials.CreateDesktopMesh(part.Mesh, reference.sharedMesh, aspect);
                    binding.Styles.Add(style.Name, new PanelStyle(part.Mesh, desktop));
                    break;
                }
            }
            if (previous != null)
            {
                previous.Restore();
            }
            Bindings[id] = binding;
            Apply(prefab, true);
            if (prefab.GetComponent<OfficeMonitorScreen>() == null)
            {
                prefab.gameObject.AddComponent<OfficeMonitorScreen>();
            }
        }

        public static void Apply(Furniture item, bool useStock)
        {
            MonitorBinding binding;
            if (Bindings.TryGetValue(item.name, out binding) && item.TheScreen != null)
            {
                binding.Apply(item, item.TheScreen.GetComponent<MeshFilter>(), FindUpperPanel(item),
                    item.GetComponent<BoxCollider>(), useStock);
            }
        }

        private static MeshRenderer FindUpperPanel(Furniture item)
        {
            foreach (ReplacementMesh part in item.ReplacementMeshes)
            {
                if (part.ReplacementName == UpperPanelKey)
                    return part.MR;
            }
            return null;
        }

        private void Awake()
        {
            monitor = GetComponent<Furniture>();
            panel = monitor.TheScreen.GetComponent<MeshFilter>();
            upperPanel = FindUpperPanel(monitor);
            selection = GetComponent<BoxCollider>();
        }

        private void LateUpdate()
        {
            MonitorBinding binding;
            if (Bindings.TryGetValue(monitor.name, out binding))
            {
                binding.Apply(monitor, panel, upperPanel, selection, true);
            }
        }

        public static void Clear()
        {
            foreach (MonitorBinding binding in Bindings.Values)
            {
                binding.Restore();
            }
            Bindings.Clear();
        }

        private sealed class MonitorBinding
        {
            public readonly Furniture Prefab;
            public readonly Dictionary<string, PanelStyle> Styles = new Dictionary<string, PanelStyle>();
            public Bounds? DualSelection;
            public string DualStyle;
            private readonly string defaultStyle;
            private readonly Material originalOn;
            private readonly Material lcdOff;
            private readonly Material desktopOn;
            private readonly Material crtOff;
            private readonly Material upperOn;
            private readonly Material upperFallback;
            private readonly Bounds originalSelection;

            public MonitorBinding(Furniture prefab, string defaultStyle, Material desktopOn, Material crtOff,
                                  Material upperOn, Material upperFallback)
            {
                Prefab = prefab;
                this.defaultStyle = defaultStyle;
                originalOn = prefab.OnMat;
                lcdOff = prefab.OffMat;
                this.desktopOn = desktopOn;
                this.crtOff = crtOff;
                this.upperOn = upperOn;
                this.upperFallback = upperFallback;
                var selection = prefab.GetComponent<BoxCollider>();
                if (selection != null)
                {
                    originalSelection = new Bounds(selection.center, selection.size);
                }
            }

            public void Apply(Furniture item, MeshFilter filter, MeshRenderer upper, BoxCollider selection, bool useStock)
            {
                string key = item.GetReplacement(0) ?? defaultStyle;
                PanelStyle style;
                if (!Styles.TryGetValue(key, out style) && !Styles.TryGetValue(defaultStyle, out style))
                {
                    return;
                }
                Mesh mesh = useStock && style.Desktop != null ? style.Desktop : style.Authored;
                Material on = key == PortraitStyle && useStock ? lcdOff :
                    useStock && style.Desktop != null ? desktopOn : originalOn;
                Material off = useStock && key == CrtStyle ? crtOff : lcdOff;
                if (filter.sharedMesh != mesh || item.OnMat != on || item.OffMat != off)
                {
                    filter.sharedMesh = mesh;
                    item.OnMat = on;
                    item.OffMat = off;
                    item.TheScreen.sharedMaterial = item.IsOn ? on : off;
                }
                if (upper != null)
                {
                    Material upperMaterial = useStock && key == StackedStyle && upperOn != null ? upperOn : upperFallback;
                    if (upperMaterial != null && upper.sharedMaterial != upperMaterial)
                    {
                        upper.sharedMaterial = upperMaterial;
                    }
                }
                if (selection != null && DualSelection.HasValue)
                {
                    Bounds bounds = key == DualStyle ? DualSelection.Value : originalSelection;
                    if (selection.center != bounds.center || selection.size != bounds.size)
                    {
                        selection.center = bounds.center;
                        selection.size = bounds.size;
                    }
                }
            }

            public void Restore()
            {
                if (Prefab != null)
                {
                    Apply(Prefab, Prefab.TheScreen.GetComponent<MeshFilter>(), FindUpperPanel(Prefab),
                        Prefab.GetComponent<BoxCollider>(), false);
                }
                foreach (PanelStyle style in Styles.Values)
                {
                    if (style.Desktop != null)
                    {
                        Object.Destroy(style.Desktop);
                    }
                }
            }
        }

        private struct PanelStyle
        {
            public readonly Mesh Authored;
            public readonly Mesh Desktop;

            public PanelStyle(Mesh authored, Mesh desktop)
            {
                Authored = authored;
                Desktop = desktop;
            }
        }
    }

    public sealed class WorkstationPower : MonoBehaviour
    {
        private const string Tower2000 = "EE_OfficeTower2000";
        private const string TowerRgb = "EE_OfficeTowerRGB";
        internal const string Tower2030 = "EE_OfficeTower2030";
        private const string StarterDraftingSupplyKit = "EE_StarterDraftingSupplyKit";
        private const string CelAnimationSupplyKit = "EE_CelAnimationSupplyKit";
        private const string DraftingSupplyKit2000 = "EE_DraftingSupplyKit2000";
        private const string StoryboardSupplyKit2015 = "EE_StoryboardSupplyKit2015";
        private const string PrecisionDraftingKit2030 = "EE_PrecisionDraftingKit2030";
        private const string CompactMIDIKeyboard = "EE_CompactMIDIKeyboard";
        private const string WeightedScoringConsole = "EE_WeightedKeyScoringConsole";
        private const string SlimAluminumKeyboard = "EE_SlimAluminumKeyboard";
        private const string ParallelRuleBoard = "EE_ParallelRuleDraftingBoard";
        private const string StoryboardDesk = "EE_StoryboardDesk";
        private const string EdgeLitDraftingStation = "EE_EdgeLitDraftingStation";

        public static bool Enabled { get; set; }

        private Furniture tower;
        private SnapPoint monitor;
        private SnapPoint keyboard;
        private SnapPoint mouse;
        private SnapPoint artistSurface;
        private SnapPoint drawingAddon;
        private Vector3 normalMousePosition;
        private InteractionPoint requiredBoardWorkPoint;
        private float towerPower;
        private float vanillaCost;

        public static void RegisterTowers()
        {
            if (ObjectDatabase.Instance == null)
            {
                return;
            }

            RegisterTower(Tower2000);
            RegisterTower(TowerRgb);
            RegisterTower(Tower2030);
            RegisterTower(StarterDraftingSupplyKit);
            RegisterTower(CelAnimationSupplyKit);
            RegisterTower(DraftingSupplyKit2000);
            RegisterTower(StoryboardSupplyKit2015);
            RegisterTower(PrecisionDraftingKit2030);
        }

        private static void RegisterTower(string id)
        {
            GameObject prefab = ObjectDatabase.Instance.GetFurniture(id);
            if (prefab != null && prefab.GetComponent<WorkstationPower>() == null)
            {
                if (prefab.AddComponent<WorkstationPower>() == null)
                {
                    Debug.LogError("Enterprise Edition could not initialize modular office power.");
                }
            }
        }

        private void Awake()
        {
            tower = GetComponent<Furniture>();
            string id = tower.name.Replace("(Clone)", "");
            GameObject prefab = ObjectDatabase.Instance.GetFurniture(id);
            Furniture baseline = prefab == null ? tower : prefab.GetComponent<Furniture>();
            towerPower = baseline.ComputerPowerModifier;
            vanillaCost = baseline.Cost * towerPower;

            foreach (SnapPoint point in tower.SnapPoints)
            {
                switch (point.Name)
                {
                    case "EE_OfficeMonitor":
                    case "EE_RGBMonitor":
                        monitor = point;
                        break;
                    case "EE_OfficeKeyboard":
                    case "EE_RGBKeyboard":
                        keyboard = point;
                        break;
                    case "EE_OfficeMouse":
                    case "EE_RGBMouse":
                        mouse = point;
                        normalMousePosition = baseline.SnapPoints[point.Id].transform.localPosition;
                        break;
                    case "EE_ArtistWorkSurface":
                    case "EE_StarterDraftingSurface":
                    case "EE_CelAnimationSurface":
                    case "EE_DrawingBoard":
                    case "EE_StoryboardSurface":
                    case "EE_EdgeLitSurface":
                        artistSurface = point;
                        break;
                    case "EE_ArtistDrawingAddon":
                        drawingAddon = point;
                        break;
                }
            }
            if (id == StarterDraftingSupplyKit || id == CelAnimationSupplyKit || id == DraftingSupplyKit2000 ||
                id == StoryboardSupplyKit2015 || id == PrecisionDraftingKit2030)
            {
                foreach (InteractionPoint point in tower.InteractionPoints)
                {
                    if (point.name == "DraftingWorkPoint")
                    {
                        requiredBoardWorkPoint = point;
                        break;
                    }
                }
            }
        }

        private void LateUpdate()
        {
            if (!tower.isTemporary && tower.Parent != null && SelectorController.Instance != null &&
                SelectorController.Instance.DoneLoading)
            {
                if (requiredBoardWorkPoint != null)
                {
                    UpdateDraftingWorkPoint(Enabled && GetPower(artistSurface) > 0f);
                    if (drawingAddon != null)
                    {
                        Vector3 position = drawingAddon.transform.localPosition;
                        Furniture table = tower.SnappedTo == null ? null : tower.SnappedTo.Parent;
                        // The Drafting Stand has a raised tray; a regular desk is flat.
                        position.y = table != null && (table.name == "EE_DraftingStand(Clone)" || table.name == "EE_DraftingStand")
                            ? .024f : 0f;
                        UpdateAttachmentPosition(drawingAddon, position);
                    }
                }
                else
                {
                    if (Enabled && artistSurface != null && keyboard != null && keyboard.MainUsedBy == null)
                    {
                        MoveLegacyInstrument();
                    }
                    UpdateScoringMousePosition();
                }
            }

            float power = towerPower;
            if (Enabled)
            {
                power += artistSurface != null && artistSurface.HasMain
                    ? GetPower(artistSurface)
                    : GetPower(monitor) + GetPower(keyboard) + GetPower(mouse);
            }
            power = Mathf.Min(power, 1f);
            if (power != tower.ComputerPowerModifier)
            {
                tower.ComputerPowerModifier = power;
                // Vanilla scales computer prices by power. Keep the set's bundled price steady.
                tower.Cost = vanillaCost / power;
            }
        }

        private void UpdateDraftingWorkPoint(bool ready)
        {
            var point = requiredBoardWorkPoint;
            if (ready)
            {
                if (point.Action != InteractionPoint.ActionType.Use)
                {
                    point.Action = InteractionPoint.ActionType.Use;
                    tower.UpdateComputerChair(tower.SnappedTo != null);
                    point.UpdateDefer();
                }
                return;
            }
            if (point.Action == InteractionPoint.ActionType.Test && point.UsedBy == null && tower.Reserved == null)
            {
                return;
            }

            // Reset the native employee action before hiding its use point so the chair and power are released.
            Actor worker = point.UsedBy;
            if (worker != null)
            {
                if (worker.UsingPoint == point)
                {
                    worker.ResetState();
                    worker.IsWorking = false;
                }
                else
                {
                    point.UsedBy = null;
                }
            }
            tower.Reserved = null;
            tower.IsOn = false;
            point.Action = InteractionPoint.ActionType.Test;
            point.UpdateDefer();
        }

        private void MoveLegacyInstrument()
        {
            Furniture previous = artistSurface.MainUsedBy;
            if (previous == null || previous.SnappedTo != artistSurface)
            {
                return;
            }
            string id = previous.name.Replace("(Clone)", "");
            if (id != CompactMIDIKeyboard && id != WeightedScoringConsole && id != SlimAluminumKeyboard)
            {
                return;
            }
            FurnitureBuilder.MoveFurn(keyboard.GetRealPos(), keyboard.transform.rotation, tower.Parent,
                null, null, 0f, false, keyboard, previous.gameObject, 0f);
        }

        private void UpdateScoringMousePosition()
        {
            if (mouse == null || keyboard == null)
            {
                return;
            }
            Furniture instrument = keyboard.MainUsedBy;
            bool useScoringLayout = Enabled && instrument != null && instrument.SnappedTo == keyboard &&
                instrument.name.Replace("(Clone)", "") == WeightedScoringConsole;
            Vector3 position = useScoringLayout ? new Vector3(.70f, normalMousePosition.y, .045f) : normalMousePosition;
            UpdateAttachmentPosition(mouse, position);
        }

        private static void UpdateAttachmentPosition(SnapPoint slot, Vector3 position)
        {
            if ((slot.transform.localPosition - position).sqrMagnitude < .00000001f)
            {
                return;
            }

            // Keep the snap ID and move the attached object with the placement point.
            slot.transform.localPosition = position;
            slot.pos = slot.GetRealPos();
            Furniture attachment = slot.MainUsedBy;
            if (attachment != null && attachment.SnappedTo == slot)
            {
                FurnitureBuilder.MoveFurn(slot.FixPosition(attachment), attachment.transform.rotation, slot.Parent.Parent,
                    null, null, 0f, false, slot, attachment.gameObject, attachment.RotationOffset);
            }
            slot.UpdateValid(false);
        }

        private static float GetPower(SnapPoint point)
        {
            Furniture part = point == null ? null : point.MainUsedBy;
            if (part == null || part.SnappedTo != point)
            {
                return 0f;
            }
            if (part.DoesSnapTo(point.Name))
            {
                return part.ComputerPowerModifier;
            }
            // Honor already-installed drawing boards from older saves until the player moves them to a supply kit.
            string id = part.name.Replace("(Clone)", "");
            bool legacyBoard = point.Name == "EE_ArtistWorkSurface" &&
                (id == ParallelRuleBoard || id == StoryboardDesk || id == EdgeLitDraftingStation);
            return legacyBoard ? part.ComputerPowerModifier : 0f;
        }
    }
}
