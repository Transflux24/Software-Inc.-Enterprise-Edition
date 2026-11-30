using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.MirrorPreview
{
    public sealed class MirrorPreviewMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Mirror Preview"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class MirrorPreviewBehaviour : ModBehaviour
    {
        private const string FurnitureId = "EE_SmallBathroomMirror";
        private const string SurfaceName = "BathroomMirrorSurface";
        private const string ToggleAction = "EEToggleMirrorReflections";
        private const int TextureSize = 48;
        private const float UpdateInterval = .20f;

        private readonly List<Mirror> mirrors = new List<Mirror>();
        private readonly HashSet<Furniture> placed = new HashSet<Furniture>();
        private readonly List<Renderer> hiddenSurfaces = new List<Renderer>();
        private SelectorController.RightClickAction toggle;
        private Camera reflectionCamera;
        private float nextScan;
        private float nextRender;
        private int nextMirror;
        private bool active;
        private bool reflectionsEnabled = true;

        public override void OnActivate()
        {
            active = true;
            toggle = new SelectorController.RightClickAction(SelectorController.ACTCAT.FURN, "Checkmark",
                SelectorController.ContextButtonGroup.Style, ToggleReflections);
            toggle.Checked = selection => reflectionsEnabled;
            SelectorController.RightClickActions[ToggleAction] = toggle;
        }

        public override void OnDeactivate()
        {
            active = false;
            Cleanup();
        }

        private void OnDestroy()
        {
            Cleanup();
        }

        private void Cleanup()
        {
            foreach (var mirror in mirrors)
            {
                RemoveToggle(mirror.Furniture);
                mirror.Release();
            }
            mirrors.Clear();
            SelectorController.RightClickAction current;
            if (SelectorController.RightClickActions.TryGetValue(ToggleAction, out current) && current == toggle)
                SelectorController.RightClickActions.Remove(ToggleAction);
            toggle = null;
            if (reflectionCamera != null)
                Destroy(reflectionCamera.gameObject);
            reflectionCamera = null;
        }

        private void ToggleReflections()
        {
            reflectionsEnabled = !reflectionsEnabled;
            nextRender = 0;
            if (!reflectionsEnabled)
                foreach (var mirror in mirrors)
                    mirror.Release();
        }

        private static void RemoveToggle(Furniture furniture)
        {
            if (furniture != null && Array.IndexOf(furniture.actions, ToggleAction) >= 0)
                furniture.actions = furniture.actions.Where(action => action != ToggleAction).ToArray();
        }

        private void LateUpdate()
        {
            if (!active)
                return;

            float now = Time.unscaledTime;
            if (now >= nextScan)
            {
                FindMirrors();
                nextScan = now + .5f;
            }

            if (!reflectionsEnabled)
                return;

            var gameplay = CameraScript.Instance;
            if (gameplay == null || gameplay.mainCam == null || now < nextRender || mirrors.Count == 0)
                return;
            nextRender = now + UpdateInterval;
            RenderVisible(gameplay.mainCam);
        }

        private void FindMirrors()
        {
            const string label = "Action" + ToggleAction;
            string[] translations;
            if (Localization.English != null && !Localization.English.TryGetValue(label, out translations))
                Localization.English.GetAllValues().Add(label, new[] { "Mirror reflections" });

            placed.Clear();
            var roomManager = GameSettings.Instance == null ? null : GameSettings.Instance.sRoomManager;
            if (roomManager != null)
            {
                foreach (var furniture in roomManager.AllFurniture)
                {
                    if (furniture == null || furniture.Parent == null || furniture.name != FurnitureId)
                        continue;
                    placed.Add(furniture);
                    if (!mirrors.Exists(mirror => mirror.Furniture == furniture))
                    {
                        var part = furniture.transform.Find(SurfaceName);
                        MeshFilter filter;
                        MeshRenderer renderer;
                        if (part == null || !part.TryGetComponent(out filter) ||
                            !filter.TryGetComponent(out renderer) || filter.sharedMesh == null ||
                            !filter.sharedMesh.isReadable)
                            continue;
                        mirrors.Add(new Mirror(furniture, filter, renderer));
                    }
                    if (Array.IndexOf(furniture.actions, ToggleAction) < 0)
                        furniture.actions = furniture.actions.Concat(new[] { ToggleAction }).ToArray();
                }
            }

            for (int i = mirrors.Count - 1; i >= 0; i--)
            {
                if (placed.Contains(mirrors[i].Furniture))
                    continue;
                RemoveToggle(mirrors[i].Furniture);
                mirrors[i].Release();
                mirrors.RemoveAt(i);
            }
        }

        private bool RenderVisible(Camera source)
        {
            var frustum = GeometryUtility.CalculateFrustumPlanes(source);
            for (int i = 0; i < mirrors.Count; i++)
            {
                int index = (nextMirror + i) % mirrors.Count;
                var mirror = mirrors[index];
                if (mirror.Renderer == null || !mirror.Renderer.enabled || !mirror.Renderer.gameObject.activeInHierarchy)
                    continue;
                if (!GeometryUtility.TestPlanesAABB(frustum, mirror.Renderer.bounds))
                    continue;
                if ((source.transform.position - mirror.Renderer.bounds.center).sqrMagnitude > 144f)
                    continue;
                if (!RenderMirror(source, mirror))
                    continue;
                nextMirror = index + 1;
                return true;
            }
            return false;
        }

        private bool RenderMirror(Camera source, Mirror mirror)
        {
            var surface = mirror.Renderer.transform;
            Vector3 normal = surface.forward;
            Vector3 plane = surface.TransformPoint(mirror.Bounds.center);
            if (Vector3.Dot(normal, source.transform.position - plane) < .03f)
                return false;

            // Crop the render to the mirror's projected bounds to spend all 48 pixels on the glass.
            Matrix4x4 sourceClip = source.projectionMatrix * source.worldToCameraMatrix;
            Vector2 min = new Vector2(float.PositiveInfinity, float.PositiveInfinity);
            Vector2 max = new Vector2(float.NegativeInfinity, float.NegativeInfinity);
            for (int i = 0; i < mirror.Vertices.Length; i++)
            {
                Vector3 p = surface.TransformPoint(mirror.Vertices[i]);
                Vector4 clip = sourceClip * new Vector4(p.x, p.y, p.z, 1f);
                if (clip.w <= .001f)
                    return false;
                Vector2 pixel = new Vector2(clip.x / clip.w, clip.y / clip.w);
                mirror.Uv[i] = pixel;
                min = Vector2.Min(min, pixel);
                max = Vector2.Max(max, pixel);
            }
            Vector2 span = max - min;
            if (span.x * source.pixelWidth < 12f || span.y * source.pixelHeight < 12f)
                return false;

            if (reflectionCamera == null)
            {
                var host = new GameObject("Bathroom mirror reflection camera");
                host.transform.SetParent(transform, false);
                reflectionCamera = host.AddComponent<Camera>();
                reflectionCamera.enabled = false;
            }

            mirror.Prepare();
            var camera = reflectionCamera;
            camera.CopyFrom(source);
            camera.enabled = false;
            camera.targetTexture = mirror.Texture;
            camera.rect = new Rect(0, 0, 1, 1);
            camera.allowHDR = false;
            camera.allowMSAA = false;
            camera.useOcclusionCulling = false;
            camera.renderingPath = RenderingPath.Forward;
            // Project the low-res reflection with the gameplay camera's visible world layers.
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.24f, .29f, .32f);
            camera.ResetCullingMatrix();

            Matrix4x4 reflection = ReflectionMatrix(normal, plane);
            Vector3 position = reflection.MultiplyPoint(source.transform.position);
            camera.transform.SetPositionAndRotation(position, Quaternion.LookRotation(
                reflection.MultiplyVector(source.transform.forward), reflection.MultiplyVector(source.transform.up)));
            Matrix4x4 view = source.worldToCameraMatrix * reflection;
            camera.worldToCameraMatrix = view;
            camera.projectionMatrix = source.projectionMatrix;
            Vector3 clipPoint = view.MultiplyPoint(plane + normal * .007f);
            Vector3 clipNormal = view.MultiplyVector(normal).normalized;
            var clipPlane = new Vector4(clipNormal.x, clipNormal.y, clipNormal.z, -Vector3.Dot(clipPoint, clipNormal));
            var crop = Matrix4x4.identity;
            crop[0, 0] = 2f / span.x;
            crop[0, 3] = -(max.x + min.x) / span.x;
            crop[1, 1] = 2f / span.y;
            crop[1, 3] = -(max.y + min.y) / span.y;
            camera.projectionMatrix = crop * camera.CalculateObliqueMatrix(clipPlane);

            hiddenSurfaces.Clear();
            foreach (var entry in mirrors)
            {
                if (entry.Renderer != null && entry.Renderer.enabled)
                {
                    entry.Renderer.enabled = false;
                    hiddenSurfaces.Add(entry.Renderer);
                }
            }

            bool priorCulling = GL.invertCulling;
            var priorTarget = RenderTexture.active;
            try
            {
                GL.invertCulling = !priorCulling;
                camera.Render();
            }
            finally
            {
                GL.invertCulling = priorCulling;
                RenderTexture.active = priorTarget;
                camera.targetTexture = null;
                foreach (var renderer in hiddenSurfaces)
                    if (renderer != null)
                        renderer.enabled = true;
                hiddenSurfaces.Clear();
            }

            for (int i = 0; i < mirror.Uv.Length; i++)
            {
                Vector2 p = mirror.Uv[i] - min;
                mirror.Uv[i] = new Vector2(p.x / span.x, p.y / span.y);
            }
            mirror.Display();
            return true;
        }

        private static Matrix4x4 ReflectionMatrix(Vector3 normal, Vector3 point)
        {
            var mirror = Matrix4x4.identity;
            float twiceDistance = 2f * Vector3.Dot(normal, point);
            for (int row = 0; row < 3; row++)
            {
                for (int column = 0; column < 3; column++)
                    mirror[row, column] -= 2f * normal[row] * normal[column];
                mirror[row, 3] = twiceDistance * normal[row];
            }
            return mirror;
        }

        private sealed class Mirror
        {
            public readonly Furniture Furniture;
            public readonly MeshFilter Filter;
            public readonly MeshRenderer Renderer;
            public readonly Vector3[] Vertices;
            public readonly Vector2[] Uv;
            public readonly Bounds Bounds;
            public RenderTexture Texture { get; private set; }

            private readonly Mesh authored;
            private readonly Material fallback;
            private Mesh projected;
            private Material display;

            public Mirror(Furniture furniture, MeshFilter filter, MeshRenderer renderer)
            {
                Furniture = furniture;
                Filter = filter;
                Renderer = renderer;
                authored = filter.sharedMesh;
                fallback = renderer.sharedMaterial;
                Bounds = authored.bounds;
                Vertices = authored.vertices;
                Uv = new Vector2[Vertices.Length];
            }

            public void Prepare()
            {
                if (Texture != null)
                    return;
                Texture = new RenderTexture(TextureSize, TextureSize, 16, RenderTextureFormat.ARGB32)
                {
                    name = "Bathroom mirror 48x48",
                    filterMode = FilterMode.Point,
                    wrapMode = TextureWrapMode.Clamp,
                    antiAliasing = 1,
                    useMipMap = false,
                    autoGenerateMips = false
                };
                Texture.Create();
                projected = Instantiate(authored);
                var shader = Shader.Find("Unlit/Texture");
                display = shader != null && shader.isSupported ? new Material(shader) : new Material(fallback);
                display.name = "Bathroom mirror live reflection";
                display.mainTexture = Texture;
                if (display.shader == fallback.shader)
                {
                    display.SetColor("_Color", Color.black);
                    display.SetTexture("_EmissionMap", Texture);
                    display.SetColor("_EmissionColor", Color.white);
                    display.EnableKeyword("_EMISSION");
                }
            }

            public void Display()
            {
                projected.uv = Uv;
                Filter.sharedMesh = projected;
                Renderer.sharedMaterial = display;
            }

            public void Release()
            {
                if (Texture == null)
                    return;
                if (Filter != null)
                    Filter.sharedMesh = authored;
                if (Renderer != null)
                    Renderer.sharedMaterial = fallback;
                if (projected != null)
                    Destroy(projected);
                if (display != null)
                    Destroy(display);
                Texture.Release();
                Destroy(Texture);
                Texture = null;
                projected = null;
                display = null;
            }
        }
    }
}
