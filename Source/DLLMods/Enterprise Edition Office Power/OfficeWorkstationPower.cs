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

        public override void OnActivate()
        {
            WorkstationPower.Enabled = true;
            WorkstationPower.RegisterTowers();
            UpdateHoloCatalog();
            OfficeMaterials.Register();
            OfficeMaterials.UpdatePlacedScreens(true);
            LegacyOfficePaint.RegisterPrefabs();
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
        }

        private void Update()
        {
            if (Time.unscaledTime >= nextRegistrationTime)
            {
                WorkstationPower.RegisterTowers();
                UpdateHoloCatalog();
                OfficeMaterials.Register();
                LegacyOfficePaint.RegisterPrefabs();
                nextRegistrationTime = Time.unscaledTime + 1f;
            }
        }

        private void UpdateHoloCatalog()
        {
            ObjectDatabase database = ObjectDatabase.Instance;
            GameSettings game = GameSettings.Instance;
            if (database == null || game == null || !game.AllowModdedFurniture ||
                database.GetFurnitureComponent(WorkstationPower.Tower2030) == null)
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
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeDesktop90s"), "Desktop90sShell", "EE_90sAquaPlastic");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeLaptop1995"), "Laptop1995TrimShell", "EE_ClamshellClearPlastic");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeMouse2000"), "Mouse2000Rim", "EE_OvalMousePlastic");
            SetTransparentShell(database.GetFurnitureComponent("EE_OfficeTowerRGB"), "RgbTowerGlazing", "EE_RGBShowcaseGlass");
            SetTransparentShell(database.GetFurnitureComponent("EE_CubicleWall"), "CubicleGlazing", "EE_CubicleFrostedGlass");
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

    public sealed class OfficeMonitorScreen : MonoBehaviour
    {
        private const string CrtStyle = "FlatCRT2000";
        private const string PortraitStyle = "PortraitLCD2000";
        private const string StackedStyle = "StackedDualDisplay2030";
        private const string UpperPanelKey = "Monitor2030Upper";
        private static readonly Dictionary<string, MonitorBinding> Bindings = new Dictionary<string, MonitorBinding>();

        private Furniture monitor;
        private MeshFilter panel;
        private MeshRenderer upperPanel;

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
                foreach (var part in style.Keys)
                {
                    if (part.Key != panelKey)
                    {
                        continue;
                    }
                    // Keep the whole RGB desktop visible on the ultrawide. The 2000 portrait has its own artwork.
                    float aspect = style.Name == CrtStyle ? 4f / 3f : style.Name == "AluminumLCD2000" ? 16f / 10f : 0f;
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
                binding.Apply(item, item.TheScreen.GetComponent<MeshFilter>(), FindUpperPanel(item), useStock);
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
        }

        private void LateUpdate()
        {
            MonitorBinding binding;
            if (Bindings.TryGetValue(monitor.name, out binding))
            {
                binding.Apply(monitor, panel, upperPanel, true);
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
            private readonly string defaultStyle;
            private readonly Material originalOn;
            private readonly Material lcdOff;
            private readonly Material desktopOn;
            private readonly Material crtOff;
            private readonly Material upperOn;
            private readonly Material upperFallback;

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
            }

            public void Apply(Furniture item, MeshFilter filter, MeshRenderer upper, bool useStock)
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
            }

            public void Restore()
            {
                if (Prefab != null)
                {
                    Apply(Prefab, Prefab.TheScreen.GetComponent<MeshFilter>(), FindUpperPanel(Prefab), false);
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

        public static bool Enabled { get; set; }

        private Furniture tower;
        private SnapPoint monitor;
        private SnapPoint keyboard;
        private SnapPoint mouse;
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
                        break;
                }
            }
        }

        private void LateUpdate()
        {
            float power = towerPower;
            if (Enabled)
            {
                power += GetPower(monitor) + GetPower(keyboard) + GetPower(mouse);
            }
            power = Mathf.Min(power, 1f);
            if (power != tower.ComputerPowerModifier)
            {
                tower.ComputerPowerModifier = power;
                // Vanilla scales computer prices by power. Keep the set's bundled price steady.
                tower.Cost = vanillaCost / power;
            }
        }

        private static float GetPower(SnapPoint point)
        {
            Furniture part = point == null ? null : point.MainUsedBy;
            return part != null && part.SnappedTo == point && part.DoesSnapTo(point.Name)
                ? part.ComputerPowerModifier
                : 0f;
        }
    }
}
