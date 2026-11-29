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
        private Furniture boundFridge;
        private Furniture boundMiniFridge;
        private readonly CountertopCooking countertopCooking = new CountertopCooking();

        public override void OnActivate()
        {
            BindFridgePrefabs();
            countertopCooking.Bind();
        }

        public override void OnDeactivate()
        {
            // Existing fridges and their prefab keep the stock clips for this session.
            countertopCooking.Unbind();
        }

        private void Update()
        {
            // The stock furniture loader can register or replace the prefab after activation.
            BindFridgePrefabs();
            countertopCooking.Bind();
            countertopCooking.ResetLoadedCookers();
        }

        private void BindFridgePrefabs()
        {
            var database = ObjectDatabase.Instance;
            if (database == null)
                return;

            BindFridgePrefab(database, "EE_KitchenFridge", "Fridge", ref boundFridge);
            BindFridgePrefab(database, "EE_KitchenMiniFridge", "Mini Fridge", ref boundMiniFridge);
        }

        private static void BindFridgePrefab(ObjectDatabase database, string id, string baseId, ref Furniture boundPrefab)
        {
            Furniture fridge = database.GetFurnitureComponent(id);
            if (fridge == null || fridge == boundPrefab)
                return;

            var rig = fridge.transform.Find("KitchenFridgeDoorRig");
            var hinge = rig == null ? null : rig.Find("Cube.003");
            var door = hinge == null ? null : hinge.Find("KitchenFridgeDoor");
            var stock = database.GetFurnitureComponent(baseId);
            var source = stock == null ? null : stock.GetComponentInChildren<Animation>(true);
            var stockHinge = source == null ? null : source.transform.Find("Cube.003");
            if (door == null || stockHinge == null || source.GetClip("InteractStart") == null ||
                source.GetClip("InteractEnd") == null)
            {
                Debug.LogWarning("Enterprise Edition could not bind " + id + " to the stock door animation.");
                boundPrefab = fridge;
                return;
            }

            // Keep the stock hinge transform for the local clip bindings. Cancel its mesh scale on the original door.
            Vector3 scale = stockHinge.localScale;
            hinge.localScale = scale;
            door.localScale = new Vector3(1f / scale.x, 1f / scale.y, 1f / scale.z);
            var animation = rig.GetComponent<Animation>();
            if (animation == null)
                animation = rig.gameObject.AddComponent<Animation>();
            animation.playAutomatically = false;
            animation.wrapMode = source.wrapMode;
            foreach (AnimationState state in source)
            {
                animation.AddClip(state.clip, state.name);
                animation[state.name].wrapMode = state.wrapMode;
            }
            fridge.InteractAnimation = true;
            boundPrefab = fridge;
        }
    }
}
