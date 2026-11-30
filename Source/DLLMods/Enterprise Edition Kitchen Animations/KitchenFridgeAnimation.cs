using System;
using System.Linq;
using UnityEngine;

namespace EnterpriseEdition.Kitchens
{
    public sealed class KitchenAnimationMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Kitchen Animations"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class KitchenAnimationBehaviour : ModBehaviour
    {
        private const string FullSizeFridge = "EE_KitchenFridge";
        private const string MiniFridge = "EE_KitchenMiniFridge";

        private Furniture boundFridge;
        private Furniture boundMiniFridge;
        private readonly CountertopCooking countertopCooking = new CountertopCooking();

        public override void OnActivate()
        {
            GameSettings.GameReady += OnGameReady;
            BindFridgePrefabs();
            BindPlacedFridges();
            countertopCooking.Bind();
        }

        public override void OnDeactivate()
        {
            GameSettings.GameReady -= OnGameReady;
            countertopCooking.Unbind();
            foreach (var door in Resources.FindObjectsOfTypeAll<KitchenFridgeDoor>())
                door.Detach();
            boundFridge = null;
            boundMiniFridge = null;
        }

        private void Update()
        {
            BindFridgePrefabs();
            countertopCooking.Bind();
            countertopCooking.ResetLoadedCookers();
        }

        private void OnGameReady(object sender, EventArgs args)
        {
            BindFridgePrefabs();
            BindPlacedFridges();
        }

        private void BindFridgePrefabs()
        {
            var database = ObjectDatabase.Instance;
            if (database == null)
                return;

            BindFridgePrefab(database.GetFurnitureComponent(FullSizeFridge), ref boundFridge);
            BindFridgePrefab(database.GetFurnitureComponent(MiniFridge), ref boundMiniFridge);
        }

        private static void BindFridgePrefab(Furniture fridge, ref Furniture boundPrefab)
        {
            if (fridge == null || fridge == boundPrefab)
                return;

            KitchenFridgeDoor.Attach(fridge);
            boundPrefab = fridge;
        }

        private static void BindPlacedFridges()
        {
            var game = GameSettings.Instance;
            if (game == null || game.sRoomManager == null)
                return;

            foreach (var fridge in game.sRoomManager.AllFurniture)
                if (fridge != null && (fridge.name == FullSizeFridge || fridge.name == MiniFridge))
                    KitchenFridgeDoor.Attach(fridge);
        }
    }

    public sealed class KitchenFridgeDoor : FurnitureInteractScript
    {
        private const float OpenAngle = -105f;
        private const float OpenSeconds = .65f;
        private const float CloseSeconds = .45f;

        [SerializeField] private Furniture fridge;
        [SerializeField] private Transform hinge;
        [SerializeField] private Quaternion closedRotation;

        private Actor opener;
        private float openness;
        private bool opening;

        internal static void Attach(Furniture fridge)
        {
            var scripts = fridge.InteractionScripts;
            if (scripts != null && scripts.Any(script => script is KitchenFridgeDoor))
                return;

            var pivot = fridge.transform.Find("KitchenFridgeDoorRig/Cube.003");
            if (pivot == null || pivot.Find("KitchenFridgeDoor") == null)
                return;

            var door = fridge.gameObject.AddComponent<KitchenFridgeDoor>();
            door.fridge = fridge;
            door.hinge = pivot;
            door.closedRotation = pivot.localRotation;
            door.enabled = false;
            fridge.InteractionScripts = (scripts ?? new FurnitureInteractScript[0]).Concat(new[] { door }).ToArray();
        }

        internal void Detach()
        {
            if (fridge != null && fridge.InteractionScripts != null)
                fridge.InteractionScripts = fridge.InteractionScripts.Where(script => script != this).ToArray();
            ResetDoor();
            enabled = false;
            Destroy(this);
        }

        public override void Interact()
        {
            if (hinge == null || fridge == null || fridge.Parent == null)
                return;

            // The stock start and end calls both invoke Interact while the employee holds the use point.
            if (opening && IsUsingFridge(opener))
            {
                StopInteract();
                return;
            }

            foreach (var point in fridge.InteractionPoints)
            {
                if (point.Action == InteractionPoint.ActionType.Use && IsUsingFridge(point.UsedBy))
                {
                    opener = point.UsedBy;
                    opening = true;
                    enabled = true;
                    return;
                }
            }
        }

        public override void StopInteract()
        {
            opening = false;
            opener = null;
        }

        private bool IsUsingFridge(Actor actor)
        {
            var point = actor == null ? null : actor.UsingPoint;
            return point != null && point.Parent == fridge && point.UsedBy == actor;
        }

        private void LateUpdate()
        {
            if (opening && !IsUsingFridge(opener))
                StopInteract();

            float target = opening ? 1f : 0f;
            float duration = opening ? OpenSeconds : CloseSeconds;
            openness = Mathf.MoveTowards(openness, target, Time.deltaTime * GameSettings.GameSpeed / duration);
            hinge.localRotation = Quaternion.AngleAxis(OpenAngle * Mathf.SmoothStep(0f, 1f, openness), Vector3.up) * closedRotation;

            if (!opening && openness == 0f)
                enabled = false;
        }

        private void OnDisable()
        {
            ResetDoor();
        }

        private void ResetDoor()
        {
            StopInteract();
            openness = 0f;
            if (hinge != null)
                hinge.localRotation = closedRotation;
        }
    }
}
