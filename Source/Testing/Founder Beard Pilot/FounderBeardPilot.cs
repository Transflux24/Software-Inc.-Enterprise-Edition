using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace EnterpriseEdition.Testing
{
    public sealed partial class FounderBeardPilot : MonoBehaviour
    {
        private const string Prefix = "EE BEARD PILOT ";
        public const string ItemName = "EE Close-Cropped Beard";
        public const string ItemKey = "Accessory" + ItemName;
        private static bool automationStarted;
        private static readonly string[] TestedSliders = {
            "Jaw width", "Jaw height", "Chin forward", "Chin height", "Mouth forward",
            "Mouth height", "Weight", "Cheekbones", "Cheeks"
        };

        // The test copy calls this at the start of the real founder editor.
        public static void Register()
        {
            var generator = ActorGenerator.Instance;
            if (generator.BodyItems.ContainsKey(ItemKey)) return;
            BeardFitData.Instance = BeardFitData.Load();

            var templates = new GameObject("Enterprise Edition local beard template");
            DontDestroyOnLoad(templates);
            templates.SetActive(false);
            var template = Instantiate(generator.BodyItems["AccessoryMens Full 01"], templates.transform, false);
            template.name = ItemName;
            var bodyItem = template.GetComponent<ActorBodyItem>();
            bodyItem.Name = ItemName;
            bodyItem.LocName = "Close-cropped beard";
            bodyItem.BlendsTransforms = new ActorBodyItem.BlendTransform[0];
            bodyItem.Blends = new ActorBodyItem.BlendKeys[0];
            bodyItem.SelfLOD1 = false;
            var stockRenderer = bodyItem.rend;
            var target = stockRenderer.gameObject;
            var material = stockRenderer.sharedMaterial;
            var shadowCasting = stockRenderer.shadowCastingMode;
            var receivesShadows = stockRenderer.receiveShadows;
            DestroyImmediate(stockRenderer);
            target.AddComponent<MeshFilter>();
            var renderer = target.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = shadowCasting;
            renderer.receiveShadows = receivesShadows;
            bodyItem.rend = renderer;

            var officeDetail = new GameObject("Close-cropped beard office detail");
            officeDetail.transform.SetParent(templates.transform, false);
            officeDetail.AddComponent<MeshFilter>();
            var officeRenderer = officeDetail.AddComponent<MeshRenderer>();
            officeRenderer.shadowCastingMode = shadowCasting;
            officeRenderer.receiveShadows = receivesShadows;
            bodyItem.LOD1 = officeDetail;

            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            if (!texture.LoadImage(File.ReadAllBytes(BeardFitData.PathFor("close-cropped-beard.png"))))
                throw new InvalidDataException("The close-cropped beard icon could not be read.");
            bodyItem.Thumbnail = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height), new Vector2(.5f, .5f));

            template.AddComponent<BeardFitFollower>();
            template.SetActive(true);
            generator.BodyItems.Add(bodyItem.Key, template);
            Debug.Log(Prefix + "REGISTERED " + bodyItem.Key);
        }

        public static void LabelPickerButton(ActorBodyItemToggle button, ActorBodyItem item)
        {
            if (item.Key == ItemKey && button.Tip != null) button.Tip.ToolTipValue = item.LocName;
        }

        // Ordinary launches leave the test copy at the normal menu for manual checks.
        public static void Begin()
        {
            // Saves apply employee appearance before the founder editor is opened.
            Register();
            string[] args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-ee-beard-probe");
            if (automationStarted || i < 0 || i + 1 == args.Length) return;
            automationStarted = true;
            var host = new GameObject("Founder beard slider probe");
            DontDestroyOnLoad(host);
            var probe = host.AddComponent<FounderBeardPilot>();
            int office = Array.IndexOf(args, "-ee-beard-office");
            var scenario = office >= 0 && office + 1 < args.Length
                ? probe.RunOffice(args[i + 1], args[office + 1]) : probe.Run(args[i + 1]);
            probe.StartCoroutine(Guard(scenario));
        }

        private static IEnumerator Guard(IEnumerator scenario)
        {
            using (scenario as IDisposable)
            {
                while (true)
                {
                    object step;
                    try
                    {
                        if (!scenario.MoveNext()) break;
                        step = scenario.Current;
                    }
                    catch (Exception error)
                    {
                        Debug.LogError(Prefix + "FAIL " + error);
                        Application.Quit(1);
                        yield break;
                    }
                    yield return step;
                }
            }
            Application.Quit(0);
        }

        private IEnumerator Run(string output)
        {
            yield return new WaitForSecondsRealtime(1f);
            Directory.CreateDirectory(output);
            yield return SceneManager.LoadSceneAsync("Customization");
            for (int i = 0; i < 8; i++) yield return null;
            var setup = ActorCustomization.Instance;
            Require(setup != null, "ActorCustomization did not start.");
            if (setup.Female) setup.ToggleGender();
            setup.ChangeCategory(0);
            setup.ResetSliders();
            setup.Anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            setup.Anim.speed = 0;
            setup.Anim.Update(0f);
            setup.ChangeCategory(2);

            var button = setup.BodyPartContent.GetComponentsInChildren<ActorBodyItemToggle>(true)
                .Single(toggle => toggle.Prefab != null && toggle.Prefab.Key == ItemKey);
            Require(button.gameObject.activeSelf, "The masculine Face tab did not show the beard option.");
            button.OnClick();
            Require(button.ActiveItem != null && button.ActiveItem.Key == ItemKey && button.Checkmark.activeSelf,
                "The real founder picker did not select the custom beard.");
            var fit = button.ActiveItem.GetComponent<BeardFitFollower>();
            var beard = button.ActiveItem;
            var reviewTint = new Color(.20f, .13f, .09f);
            beard.SetColor("Beard", reviewTint);
            foreach (var part in setup.BodyItems)
                if (part.Type == ActorBodyItem.BodyType.Hair || part.Type == ActorBodyItem.BodyType.Head)
                    part.SetColor("Hair", reviewTint);
            setup.SaveActiveStyle();
            Debug.Log(Prefix + "PICKER selected=" + button.ActiveItem.Key);
            yield return null;

            var sliders = setup.HeadSliderContent.GetComponentsInChildren<BodySliderGroup>(true)
                .SelectMany(group => group.Sliders).ToDictionary(entry => entry.Key, entry => entry.Value.Value);
            foreach (string name in TestedSliders)
                Require(sliders.ContainsKey(name), "Missing real founder slider: " + name);
            var baselines = TestedSliders.ToDictionary(name => name, name => sliders[name].value);
            var head = setup.BodyItems.Single(item => item.Type == ActorBodyItem.BodyType.Head);
            var headRenderer = (SkinnedMeshRenderer)head.rend;
            headRenderer.updateWhenOffscreen = true;
            var reference = new Dictionary<string, float>();
            foreach (string name in TestedSliders) reference[name] = head.GetBlendValue(name);
            setup.ChangeCategory(0);

            string caseFolder = Path.Combine(output, "geometry");
            Directory.CreateDirectory(caseFolder);
            var baseline = Capture(fit, caseFolder, "00-neutral");
            var baselineBounds = new Bounds(fit.HeadWorld[0], Vector3.zero);
            foreach (Vector3 vertex in fit.HeadWorld) baselineBounds.Encapsulate(vertex);
            Debug.Log(Prefix + "HEAD bounds=" + baselineBounds.size.ToString("F4")
                + " scale=" + headRenderer.transform.lossyScale.ToString("F4")
                + " bones=" + headRenderer.bones.Length + " pelvis=" + headRenderer.bones[0].position.ToString("F4")
                + " head=" + headRenderer.bones[15].position.ToString("F4"));
            if (baselineBounds.size.y <= .08f)
            {
                for (var part = headRenderer.transform; part != null; part = part.parent)
                    Debug.Log(Prefix + "HEAD TRANSFORM " + part.name + " local=" + part.localScale.ToString("G7")
                        + " world=" + part.lossyScale.ToString("G7") + " active=" + part.gameObject.activeInHierarchy);
                Debug.Log(Prefix + "HEAD BONE SCALE " + headRenderer.bones[15].lossyScale.ToString("G7"));
            }
            Require(baselineBounds.size.y > .08f, "Unity did not produce an evaluable head mesh.");
            var camera = MakeCaptureCamera(setup);
            Snapshot(setup, fit, camera, Path.Combine(output, "00-neutral.png"), 0f);

            int cases = 1;
            foreach (string name in TestedSliders)
            {
                Slider slider = sliders[name];
                float[] values = { slider.minValue, slider.maxValue };
                foreach (float value in values)
                {
                    slider.value = value;
                    yield return null;
                    string slug = name.ToLowerInvariant().Replace(' ', '-') + (value == slider.minValue ? "-min" : "-max");
                    Capture(fit, caseFolder, slug);
                    float live = head.GetBlendValue(name);
                    Require(Mathf.Abs(live - value) < .05f, "The actual head morph did not follow " + name);
                    float movement = LargestMovement(baseline, fit.BeardWorld);
                    if (Mathf.Abs(reference[name] - live) > .05f)
                        Require(movement > .00005f, "The beard did not move with " + name);
                    Debug.Log(Prefix + "SLIDER " + name + "=" + live.ToString("F0", CultureInfo.InvariantCulture)
                        + " beardMotionMm=" + (1000f * movement).ToString("F2", CultureInfo.InvariantCulture));
                    cases++;
                    slider.value = baselines[name];
                    yield return null;
                }
            }

            string[][] high = {
                new[] { "Jaw width", "Jaw height", "Chin forward", "Weight", "Cheeks" },
                new[] { "Mouth forward", "Mouth height", "Chin height", "Chin forward" }
            };
            for (int i = 0; i < high.Length; i++)
            {
                foreach (string name in TestedSliders)
                    sliders[name].value = high[i].Contains(name) ? sliders[name].maxValue : sliders[name].minValue;
                yield return null;
                string slug = i == 0 ? "01-wide-jaw" : "02-narrow-jaw-forward-mouth";
                Capture(fit, caseFolder, slug);
                Snapshot(setup, fit, camera, Path.Combine(output, slug + ".png"), 32f);
                cases++;
            }
            foreach (string name in TestedSliders) sliders[name].value = baselines[name];
            yield return null;
            var restored = Capture(fit, caseFolder, "03-reset");
            Require(LargestMovement(baseline, restored) < .00010f, "Reset did not restore the neutral fit.");
            setup.SaveActiveStyle();
            Require(setup.FManager.SelFounder.Style.Any(item => item.Key == ItemKey), "Founder style lost the new item.");
            Debug.Log(Prefix + "PASS cases=" + (cases + 1) + " nativeSliderEndpoints=" + (2 * TestedSliders.Length));
        }

        private static Vector3[] Capture(BeardFitFollower fit, string folder, string name)
        {
            Require(fit.Refresh(), "Could not bind the beard to the real founder head for " + name);
            using (var writer = new BinaryWriter(File.Create(Path.Combine(folder, name + ".bin"))))
            {
                WritePositions(writer, fit.HeadWorld);
                WritePositions(writer, fit.BeardWorld);
            }
            return (Vector3[])fit.BeardWorld.Clone();
        }

        private static void WritePositions(BinaryWriter writer, Vector3[] positions)
        {
            writer.Write(positions.Length);
            foreach (Vector3 vertex in positions)
            {
                writer.Write(vertex.x);
                writer.Write(vertex.y);
                writer.Write(vertex.z);
            }
        }

        private static float LargestMovement(Vector3[] initial, Vector3[] updated)
        {
            float distance = 0f;
            for (int i = 0; i < initial.Length; i++) distance = Mathf.Max(distance, (initial[i] - updated[i]).sqrMagnitude);
            return Mathf.Sqrt(distance);
        }

        private static Camera MakeCaptureCamera(ActorCustomization setup)
        {
            var source = setup.MainCamera.GetComponent<Camera>() ?? Camera.main;
            Require(source != null, "The founder camera was missing.");
            var camera = new GameObject("Beard pilot capture camera").AddComponent<Camera>();
            camera.CopyFrom(source);
            camera.enabled = false;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.18f, .21f, .24f);
            camera.nearClipPlane = .02f;
            camera.farClipPlane = 10f;
            camera.orthographic = true;
            camera.allowHDR = false;
            return camera;
        }

        private static void Snapshot(ActorCustomization setup, BeardFitFollower fit, Camera camera, string filename, float yaw)
        {
            var bounds = new Bounds(fit.HeadWorld[0], Vector3.zero);
            foreach (Vector3 vertex in fit.HeadWorld) bounds.Encapsulate(vertex);
            Vector3 direction = setup.CameraPositions[1].position - bounds.center;
            direction.y = 0;
            direction = Quaternion.AngleAxis(yaw, Vector3.up) * direction.normalized;
            var center = bounds.center + Vector3.up * .025f;
            camera.transform.SetPositionAndRotation(center + direction * 1.2f,
                Quaternion.LookRotation(-direction, Vector3.up));
            camera.orthographicSize = .72f * bounds.size.y;
            var target = RenderTexture.GetTemporary(800, 800, 24, RenderTextureFormat.ARGB32);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(800, 800, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = target;
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, 800, 800), 0, 0, false);
                pixels.Apply();
                File.WriteAllBytes(filename, pixels.EncodeToPNG());
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Destroy(pixels);
            }
        }

        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }
    }

    internal sealed class BeardFitData
    {
        internal struct Anchor
        {
            internal int A, B, C;
            internal float U, V, Depth;
        }

        internal static BeardFitData Instance;
        internal int HeadVertices;
        internal uint HeadTopology;
        internal Anchor[] Anchors;
        internal int[] Triangles;

        internal static string PathFor(string name) => Path.Combine(Path.Combine(Application.dataPath, "BeardPilot"), name);

        internal static BeardFitData Load()
        {
            using (var input = new BinaryReader(File.OpenRead(PathFor("close-cropped-beard.bin"))))
            {
                if (new string(input.ReadChars(4)) != "EEB1") throw new InvalidDataException("Bad beard fit signature.");
                var data = new BeardFitData { HeadVertices = input.ReadInt32(), HeadTopology = input.ReadUInt32() };
                data.Anchors = new Anchor[input.ReadInt32()];
                data.Triangles = new int[input.ReadInt32() * 3];
                input.ReadInt32(); // Outer surface triangle count used by the geometry check.
                for (int i = 0; i < data.Anchors.Length; i++)
                {
                    data.Anchors[i] = new Anchor { A = input.ReadInt32(), B = input.ReadInt32(), C = input.ReadInt32(),
                        U = input.ReadSingle(), V = input.ReadSingle(), Depth = input.ReadSingle() };
                }
                for (int i = 0; i < data.Triangles.Length; i++) data.Triangles[i] = input.ReadInt32();
                return data;
            }
        }

        internal static uint TopologyHash(int[] indices)
        {
            uint hash = 2166136261u;
            foreach (int index in indices) hash = unchecked((hash ^ (uint)index) * 16777619u);
            return hash;
        }
    }

    public sealed class BeardFitFollower : MonoBehaviour
    {
        private IStylable owner;
        private MeshFilter filter;
        private Mesh fitted;
        private SkinnedMeshRenderer validatedHead;
        private Vector3[] local;
        private HeadSkinGeometry skin;
        private MeshFilter alternateFilter;
        private Mesh alternateMesh;
        private HeadSkinGeometry alternateSkin;
        private BeardFitData.Anchor[] alternateAnchors;
        private int[] alternateTriangles;
        private int[][] alternateCandidates;
        private Vector3[] alternateHead, alternateLocal;
        internal Vector3[] HeadWorld { get; private set; }
        internal Vector3[] BeardWorld { get; private set; }
        internal Vector3[] AlternateHeadWorld => alternateHead;
        internal Vector3[] AlternateBeardWorld { get; private set; }

        private void LateUpdate()
        {
            Refresh();
        }

        internal bool Refresh()
        {
            if (owner == null) owner = GetComponentsInParent<MonoBehaviour>().OfType<IStylable>().FirstOrDefault();
            if (owner == null) return false;
            var data = BeardFitData.Instance;
            var headItem = owner.BodyItems.FirstOrDefault(part => part != null && part.gameObject.activeSelf
                && part.Type == ActorBodyItem.BodyType.Head);
            var head = headItem?.rend as SkinnedMeshRenderer;
            if (head == null) return false;
            if (head != validatedHead)
            {
                if (head.sharedMesh.vertexCount != data.HeadVertices
                    || BeardFitData.TopologyHash(head.sharedMesh.GetTriangles(0)) != data.HeadTopology)
                    return false;
                skin = new HeadSkinGeometry(head);
                validatedHead = head;
            }
            if (filter == null)
            {
                filter = GetComponent<ActorBodyItem>().rend.GetComponent<MeshFilter>();
                filter.sharedMesh = null;
                fitted = new Mesh { name = "Enterprise Edition close-cropped beard" };
                fitted.MarkDynamic();
                HeadWorld = new Vector3[data.HeadVertices];
                BeardWorld = new Vector3[data.Anchors.Length];
                local = new Vector3[data.Anchors.Length];
            }

            skin.Evaluate(HeadWorld);
            FitMesh(filter, fitted, data.Anchors, HeadWorld, BeardWorld, local, data.Triangles);
            var alternate = GetComponent<ActorBodyItem>().LOD1Renderer;
            if (alternate != null)
            {
                if (alternateFilter == null)
                    InitializeAlternate(data, (SkinnedMeshRenderer)headItem.LOD1Renderer, alternate);
                alternateSkin.Evaluate(alternateHead);
                UpdateAlternateAnchors(data);
                FitMesh(alternateFilter, alternateMesh, alternateAnchors, alternateHead, AlternateBeardWorld,
                    alternateLocal, data.Triangles);
            }
            return true;
        }

        private static void FitMesh(MeshFilter filter, Mesh mesh, BeardFitData.Anchor[] anchors, Vector3[] head,
            Vector3[] beard, Vector3[] local, int[] triangles)
        {
            var toLocal = filter.transform.worldToLocalMatrix;
            for (int i = 0; i < anchors.Length; i++)
            {
                var fit = anchors[i];
                Vector3 endpoint = head[fit.A];
                Vector3 u = head[fit.B] - endpoint;
                Vector3 v = head[fit.C] - endpoint;
                // Anchors use the opposite winding from the Unity mesh index buffer.
                Vector3 normal = Vector3.Cross(v, u).normalized;
                beard[i] = endpoint + fit.U * u + fit.V * v
                    + normal * (fit.Depth * Mathf.Sqrt(u.sqrMagnitude + v.sqrMagnitude));
                local[i] = toLocal.MultiplyPoint3x4(beard[i]);
            }
            mesh.vertices = local;
            if (filter.sharedMesh != mesh)
            {
                mesh.triangles = triangles;
                filter.sharedMesh = mesh;
            }
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
        }

        private void InitializeAlternate(BeardFitData data, SkinnedMeshRenderer office, Renderer renderer)
        {
            alternateMesh = new Mesh { name = "Enterprise Edition close-cropped beard office detail" };
            alternateMesh.MarkDynamic();
            alternateSkin = new HeadSkinGeometry(office);
            alternateTriangles = office.sharedMesh.GetTriangles(0);
            alternateHead = new Vector3[office.sharedMesh.vertexCount];
            alternateSkin.Evaluate(alternateHead);
            AlternateBeardWorld = new Vector3[data.Anchors.Length];
            alternateAnchors = new BeardFitData.Anchor[data.Anchors.Length];
            alternateLocal = new Vector3[data.Anchors.Length];
            alternateCandidates = new int[data.Anchors.Length][];
            // Collect nearby office facets after both native meshes have been rigged into world space.
            var centers = new Vector3[alternateTriangles.Length / 3];
            var radiiSquared = new float[centers.Length];
            for (int face = 0; face < centers.Length; face++)
            {
                Vector3 a = alternateHead[alternateTriangles[face * 3]];
                Vector3 b = alternateHead[alternateTriangles[face * 3 + 1]];
                Vector3 c = alternateHead[alternateTriangles[face * 3 + 2]];
                Vector3 center = (a + b + c) / 3f;
                float radius = Mathf.Max((a - center).sqrMagnitude, (b - center).sqrMagnitude, (c - center).sqrMagnitude);
                centers[face] = center;
                radiiSquared[face] = Mathf.Pow(Mathf.Sqrt(radius) + .018f, 2f);
            }
            var candidates = new List<int>();
            for (int i = 0; i < alternateCandidates.Length; i++)
            {
                candidates.Clear();
                for (int face = 0; face < centers.Length; face++)
                    if ((BeardWorld[i] - centers[face]).sqrMagnitude <= radiiSquared[face]) candidates.Add(face * 3);
                alternateCandidates[i] = candidates.ToArray();
            }
            alternateFilter = renderer.GetComponent<MeshFilter>();
        }

        private void UpdateAlternateAnchors(BeardFitData data)
        {
            var near = HeadWorld;
            for (int i = 0; i < data.Anchors.Length; i++)
            {
                var fit = data.Anchors[i];
                Vector3 u = near[fit.B] - near[fit.A];
                Vector3 v = near[fit.C] - near[fit.A];
                Vector3 point = near[fit.A] + fit.U * u + fit.V * v;
                float depth = fit.Depth * Mathf.Sqrt(u.sqrMagnitude + v.sqrMagnitude);
                Vector3 normal = Vector3.Cross(v, u).normalized;
                float nearest = NearestAlternateAnchor(point, normal, depth, alternateCandidates[i], out alternateAnchors[i]);
                if (nearest > .005f * .005f
                    && float.IsPositiveInfinity(NearestAlternateAnchor(point, normal, depth, null, out alternateAnchors[i])))
                    throw new InvalidDataException("No matching office head facet for the beard.");
            }
        }

        private float NearestAlternateAnchor(Vector3 point, Vector3 normal, float depth, int[] candidates, out BeardFitData.Anchor anchor)
        {
            var far = alternateHead;
            var triangles = alternateTriangles;
            float nearest = float.PositiveInfinity;
            anchor = default(BeardFitData.Anchor);
            int count = candidates == null ? triangles.Length / 3 : candidates.Length;
            for (int i = 0; i < count; i++)
            {
                int j = candidates == null ? i * 3 : candidates[i];
                int a = triangles[j], b = triangles[j + 2], c = triangles[j + 1];
                Vector3 edgeU = far[b] - far[a], edgeV = far[c] - far[a];
                if (Vector3.Dot(Vector3.Cross(edgeV, edgeU), normal) <= 0f) continue;
                if (!ClosestTriangleCoordinates(point - far[a], edgeU, edgeV, out float s, out float t)) continue;
                float distance = (far[a] + s * edgeU + t * edgeV - point).sqrMagnitude;
                if (distance >= nearest) continue;
                nearest = distance;
                // The coarser jaw facets need a little extra clearance along the shell.
                anchor = new BeardFitData.Anchor { A = a, B = b, C = c, U = s, V = t,
                    Depth = (depth + .0004f) / Mathf.Sqrt(edgeU.sqrMagnitude + edgeV.sqrMagnitude) };
            }
            return nearest;
        }

        private static bool ClosestTriangleCoordinates(Vector3 point, Vector3 u, Vector3 v, out float s, out float t)
        {
            float uu = u.sqrMagnitude, vv = v.sqrMagnitude, uv = Vector3.Dot(u, v);
            float determinant = uu * vv - uv * uv;
            s = t = 0f;
            if (determinant <= 0f) return false;
            float pu = Vector3.Dot(point, u), pv = Vector3.Dot(point, v);
            s = (pu * vv - pv * uv) / determinant;
            t = (pv * uu - pu * uv) / determinant;
            if (s >= 0f && t >= 0f && s + t <= 1f) return true;

            float alongU = Mathf.Clamp01(pu / uu), alongV = Mathf.Clamp01(pv / vv);
            var opposite = v - u;
            float across = Mathf.Clamp01(Vector3.Dot(point - u, opposite) / opposite.sqrMagnitude);
            float distU = (point - alongU * u).sqrMagnitude;
            float distV = (point - alongV * v).sqrMagnitude;
            float distAcross = (point - u - across * opposite).sqrMagnitude;
            if (distU <= distV && distU <= distAcross) { s = alongU; t = 0f; }
            else if (distV <= distAcross) { s = 0f; t = alongV; }
            else { s = 1f - across; t = across; }
            return true;
        }

        private void OnDestroy()
        {
            if (fitted != null) Destroy(fitted);
            if (alternateMesh != null) Destroy(alternateMesh);
        }
    }

    internal sealed class HeadSkinGeometry
    {
        private readonly SkinnedMeshRenderer head;
        private readonly Vector3[] sourceVertices, morphed;
        private readonly Vector3[][] morphDeltas;
        private readonly BoneWeight[] weights;
        private readonly Transform[] bones;
        private readonly Matrix4x4[] bindPoses, skinMatrices;

        internal HeadSkinGeometry(SkinnedMeshRenderer renderer)
        {
            head = renderer;
            var source = head.sharedMesh;
            sourceVertices = source.vertices;
            morphed = new Vector3[sourceVertices.Length];
            weights = source.boneWeights;
            bones = head.bones;
            bindPoses = source.bindposes;
            skinMatrices = new Matrix4x4[bones.Length];
            morphDeltas = new Vector3[source.blendShapeCount][];
            for (int i = 0; i < morphDeltas.Length; i++)
            {
                if (source.GetBlendShapeFrameCount(i) != 1 || source.GetBlendShapeFrameWeight(i, 0) != 100f)
                    throw new InvalidDataException("The beard pilot expects one 100-weight frame per face morph.");
                morphDeltas[i] = new Vector3[sourceVertices.Length];
                source.GetBlendShapeFrameVertices(i, 0, morphDeltas[i], null, null);
            }
        }

        internal void Evaluate(Vector3[] world)
        {
            // Native morph transforms can zero the renderer container, so use the live bones.
            Array.Copy(sourceVertices, morphed, morphed.Length);
            for (int shape = 0; shape < morphDeltas.Length; shape++)
            {
                float influence = head.GetBlendShapeWeight(shape) / 100f;
                if (influence == 0f) continue;
                var delta = morphDeltas[shape];
                for (int i = 0; i < morphed.Length; i++) morphed[i] += delta[i] * influence;
            }
            for (int bone = 0; bone < bones.Length; bone++) skinMatrices[bone] = bones[bone].localToWorldMatrix * bindPoses[bone];
            for (int i = 0; i < morphed.Length; i++)
            {
                var weight = weights[i];
                var vertex = morphed[i];
                world[i] = WeightVertex(vertex, weight.boneIndex0, weight.weight0)
                    + WeightVertex(vertex, weight.boneIndex1, weight.weight1)
                    + WeightVertex(vertex, weight.boneIndex2, weight.weight2)
                    + WeightVertex(vertex, weight.boneIndex3, weight.weight3);
            }
        }

        private Vector3 WeightVertex(Vector3 vertex, int bone, float influence)
        {
            return influence == 0f ? Vector3.zero : skinMatrices[bone].MultiplyPoint3x4(vertex) * influence;
        }
    }
}
