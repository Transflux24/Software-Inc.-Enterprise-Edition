using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace EnterpriseEdition.CabinetRuns
{
    public sealed class CabinetRunMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Cabinet Runs"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class CabinetRunBehaviour : ModBehaviour
    {
        private const string SelectRunAction = "EESelectCabinetRun";
        private const string PartPrefix = "CabinetRun";
        private const float JoinTolerance = .018f;

        private static readonly HashSet<string> supportedModels = new HashSet<string>
        {
            "EE_KitchenBaseCabinet", "EE_OfficeStorageCabinet", "EE_OverheadCabinet"
        };

        private readonly Dictionary<Furniture, Cabinet> cabinets = new Dictionary<Furniture, Cabinet>();
        private readonly HashSet<Furniture> present = new HashSet<Furniture>();
        private readonly HashSet<Cabinet> grouped = new HashSet<Cabinet>();
        private readonly List<Furniture> removed = new List<Furniture>();
        private readonly List<Cabinet> row = new List<Cabinet>();
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private SelectorController.RightClickAction action;
        private float nextRefresh;

        public override void OnActivate()
        {
            action = new SelectorController.RightClickAction(
                SelectorController.ACTCAT.FURN, "MoreFurniture",
                SelectorController.ContextButtonGroup.Select, SelectRun);
            SelectorController.RightClickActions.Add(SelectRunAction, action);
            RegisterLabel();
        }

        public override void OnDeactivate()
        {
            SelectorController.RightClickAction current;
            if (SelectorController.RightClickActions.TryGetValue(SelectRunAction, out current) && current == action)
                SelectorController.RightClickActions.Remove(SelectRunAction);
            action = null;
            foreach (var cabinet in cabinets.Values)
                cabinet.Clear();
            cabinets.Clear();
        }

        private static void RegisterLabel()
        {
            const string key = "Action" + SelectRunAction;
            string[] translations;
            if (Localization.English != null && !Localization.English.TryGetValue(key, out translations))
                Localization.English.GetAllValues().Add(key, new[] { "Select cabinet run" });
        }

        private void LateUpdate()
        {
            if (action == null)
                return;

            if (Time.unscaledTime >= nextRefresh)
            {
                nextRefresh = Time.unscaledTime + .25f;
                RegisterLabel();
                RefreshRuns();
            }

            foreach (var cabinet in cabinets.Values)
                foreach (var part in cabinet.Parts)
                    part.SyncRendering(properties);
        }

        private void RefreshRuns()
        {
            present.Clear();
            var manager = GameSettings.Instance == null ? null : GameSettings.Instance.sRoomManager;
            if (manager != null)
            {
                foreach (var furniture in manager.AllFurniture)
                {
                    if (furniture == null || furniture.Parent == null || !supportedModels.Contains(furniture.name))
                        continue;
                    if (!cabinets.ContainsKey(furniture))
                    {
                        var cabinet = new Cabinet(furniture);
                        if (cabinet.Parts.Length == 0)
                            continue;
                        cabinets.Add(furniture, cabinet);
                    }
                    present.Add(furniture);
                }
            }

            removed.Clear();
            foreach (var entry in cabinets)
            {
                if (present.Contains(entry.Key))
                    continue;
                entry.Value.Clear();
                removed.Add(entry.Key);
            }
            foreach (var furniture in removed)
                cabinets.Remove(furniture);

            grouped.Clear();
            foreach (var cabinet in cabinets.Values)
            {
                if (grouped.Contains(cabinet))
                    continue;
                CollectRow(cabinet);
                var leader = row[0];
                float extra = Vector3.Dot(row[row.Count - 1].Position - leader.Position, leader.Right);
                foreach (var member in row)
                {
                    grouped.Add(member);
                    member.SetRun(row.Count > 1, member == leader, extra);
                }
            }
        }

        private void CollectRow(Cabinet cabinet)
        {
            row.Clear();
            var first = cabinet;
            for (var previous = FindAdjacent(first, -1f); previous != null; previous = FindAdjacent(first, -1f))
                first = previous;

            for (var current = first; current != null; current = FindAdjacent(current, 1f))
                row.Add(current);
        }

        private Cabinet FindAdjacent(Cabinet cabinet, float direction)
        {
            var furniture = cabinet.Furniture;
            var rotation = furniture.transform.rotation;
            var target = cabinet.Position + cabinet.Right * direction;
            var finish = furniture.ActualColorPrimary;
            var style = furniture.GetReplacement(0);
            foreach (var candidate in cabinets.Values)
            {
                var other = candidate.Furniture;
                if (other == furniture || other.Parent != furniture.Parent || other.name != furniture.name)
                    continue;
                if ((candidate.Position - target).sqrMagnitude > JoinTolerance * JoinTolerance)
                    continue;
                if (Quaternion.Angle(rotation, other.transform.rotation) > .1f)
                    continue;
                if (!finish.Equals(other.ActualColorPrimary) || style != other.GetReplacement(0))
                    continue;
                return candidate;
            }
            return null;
        }

        private void SelectRun(Selectable[] selection, SelectorController selector)
        {
            RefreshRuns();
            foreach (var furniture in selection.OfType<Furniture>())
            {
                Cabinet cabinet;
                if (!cabinets.TryGetValue(furniture, out cabinet))
                    continue;
                CollectRow(cabinet);
                selector.SetSelection(row.Select(member => (Selectable)member.Furniture));
                return;
            }
        }

        private sealed class Cabinet
        {
            public readonly Furniture Furniture;
            public readonly ContinuousPart[] Parts;
            public Vector3 Position { get { return Furniture.OriginalPosition; } }
            public Vector3 Right { get { return Furniture.transform.right; } }

            public Cabinet(Furniture furniture)
            {
                Furniture = furniture;
                Parts = furniture.GetComponentsInChildren<MeshFilter>(true)
                    .Where(filter => filter.name.StartsWith(PartPrefix, StringComparison.Ordinal) &&
                        filter.sharedMesh != null && filter.sharedMesh.isReadable)
                    .Select(filter => new ContinuousPart(filter))
                    .ToArray();
            }

            public void SetRun(bool joined, bool leader, float extra)
            {
                bool hasAction = Array.IndexOf(Furniture.actions, SelectRunAction) >= 0;
                if (joined != hasAction)
                {
                    Furniture.actions = joined
                        ? Furniture.actions.Concat(new[] { SelectRunAction }).ToArray()
                        : Furniture.actions.Where(key => key != SelectRunAction).ToArray();
                }

                foreach (var part in Parts)
                    part.SetRun(joined, leader ? extra : 0f);
            }

            public void Clear()
            {
                if (Furniture != null)
                    SetRun(false, false, 0f);
                else
                    foreach (var part in Parts)
                        part.SetRun(false, 0f);
            }
        }

        private sealed class ContinuousPart
        {
            private readonly MeshFilter source;
            private readonly MeshRenderer original;
            private Mesh extended;
            private MeshRenderer overlay;
            private float extension;
            private bool hidden;
            private ShadowCastingMode originalShadows;

            public ContinuousPart(MeshFilter source)
            {
                this.source = source;
                original = source.GetComponent<MeshRenderer>();
            }

            public void SetRun(bool joined, float extra)
            {
                if (original != null && joined != hidden)
                {
                    if (joined)
                        originalShadows = original.shadowCastingMode;
                    original.shadowCastingMode = joined ? ShadowCastingMode.ShadowsOnly : originalShadows;
                    hidden = joined;
                }

                if (Mathf.Abs(extension - extra) < .0001f)
                    return;

                extension = extra;
                if (overlay != null)
                    UnityEngine.Object.Destroy(overlay.gameObject);
                if (extended != null)
                    UnityEngine.Object.Destroy(extended);
                overlay = null;
                extended = null;

                if (extra <= 0f || original == null)
                    return;

                // The authored profiles are centered on X. Move the ends apart while preserving their bevels.
                extended = UnityEngine.Object.Instantiate(source.sharedMesh);
                extended.name = source.sharedMesh.name + " (cabinet run)";
                var vertices = extended.vertices;
                for (int i = 0; i < vertices.Length; i++)
                    vertices[i].x += Math.Sign(vertices[i].x) * extra * .5f;
                extended.vertices = vertices;
                extended.RecalculateBounds();

                // The stock placement tools read the original mesh, including inactive children.
                var model = new GameObject("Joined " + source.name) { tag = "IgnoreMesh", layer = source.gameObject.layer };
                model.transform.SetParent(source.transform, false);
                model.transform.localPosition = Vector3.right * extra * .5f;
                model.AddComponent<MeshFilter>().sharedMesh = extended;
                overlay = model.AddComponent<MeshRenderer>();
                overlay.sharedMaterials = original.sharedMaterials;
                overlay.shadowCastingMode = originalShadows;
                overlay.receiveShadows = original.receiveShadows;
            }

            public void SyncRendering(MaterialPropertyBlock properties)
            {
                if (original == null || !hidden)
                    return;
                // Room visibility refreshes can reset the native renderer's shadow mode.
                if (original.shadowCastingMode != ShadowCastingMode.ShadowsOnly)
                {
                    originalShadows = original.shadowCastingMode;
                    original.shadowCastingMode = ShadowCastingMode.ShadowsOnly;
                }
                if (overlay == null)
                    return;
                overlay.enabled = original.enabled;
                overlay.shadowCastingMode = originalShadows;
                if (overlay.sharedMaterial != original.sharedMaterial)
                    overlay.sharedMaterial = original.sharedMaterial;
                original.GetPropertyBlock(properties);
                overlay.SetPropertyBlock(properties);
            }
        }
    }
}
