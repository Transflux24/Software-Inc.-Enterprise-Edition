using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnterpriseEdition.Kitchens
{
    internal sealed class CountertopCooking
    {
        private const string CookerType = "Countertop Cooker";
        private const string FridgeNode = "GoToMinifridge";
        private const float DetourRadiusSquared = 36f;
        private const float Stroke = .65f;
        private const float OpenPause = .55f;
        private const float OpenCycle = 2 * Stroke + OpenPause;
        private static readonly Vector3 MicrowaveHinge = new Vector3(.197f, 0f, .159f);
        private static readonly Vector3 ToasterOvenHinge = new Vector3(0f, .076f, .152f);

        private readonly Dictionary<BehaviorNode, Binding> bindings = new Dictionary<BehaviorNode, Binding>();
        private readonly Dictionary<Actor, Heating> heating = new Dictionary<Actor, Heating>();
        private GameSettings loadedGame;

        internal void Bind()
        {
            if (GameData.AITrees == null)
                return;

            foreach (var tree in GameData.AITrees.Values)
            {
                BehaviorNode node;
                if (tree.TryGetValue(FridgeNode, out node) && node.Atomic && !bindings.ContainsKey(node))
                    bindings.Add(node, new Binding(this, node));
            }
        }

        internal void Unbind()
        {
            ClearJobs();
            loadedGame = null;
            foreach (Binding binding in bindings.Values)
                binding.Restore();
            bindings.Clear();
        }

        internal void ResetLoadedCookers()
        {
            var game = GameSettings.Instance;
            if (game == null || game.PreSimActive || SelectorController.Instance == null ||
                !SelectorController.Instance.DoneLoading)
            {
                loadedGame = null;
                return;
            }
            if (game == loadedGame)
                return;

            ClearJobs();
            loadedGame = game;
            foreach (Furniture furniture in game.sRoomManager.AllFurniture)
            {
                if (IsCooker(furniture) && furniture.IsOn)
                    furniture.IsOn = false;
            }
        }

        private void ClearJobs()
        {
            foreach (var entry in heating)
                Finish(entry.Key, entry.Value);
            heating.Clear();
        }

        private int Run(Actor actor, Func<Actor, int> vanillaRun)
        {
            Heating job;
            if (heating.TryGetValue(actor, out job))
            {
                if (job.Step(actor))
                    return 1;
                Stop(actor);
                return 2;
            }

            // Saves retain the stock node name and meal. Resume eating if a detour was in progress.
            if (actor.ReservedFridge == null && HasPackedLunch(actor))
            {
                if (actor.UsingPoint != null && IsCooker(actor.UsingPoint.Parent))
                    Finish(actor, new Heating(actor.UsingPoint.Parent, actor.Food));
                return 2;
            }

            Holdable previousMeal = actor.Food;
            int result = vanillaRun(actor);
            if (result == 2 && actor.Food != previousMeal && HasPackedLunch(actor) && actor.currentRoom != null)
            {
                Room room = actor.currentRoom;
                var points = actor.FindFurniture(CookerType, InteractionPoint.ActionType.Use, maxDistance: 1,
                    fromRoom: room, filter: f => f.Parent == room && f.SnappedTo != null && !f.Broken() &&
                        f.transform.Find("CookerMotion") != null, canQueue: false, maxSq: DetourRadiusSquared);
                if (actor.PathToFurniture(points, warning: false))
                {
                    heating.Add(actor, new Heating(actor.UsingPoint.Parent, actor.Food));
                    return 1;
                }
            }
            return result;
        }

        private static bool HasPackedLunch(Actor actor)
        {
            return actor.Food != null && actor.Food.Type == "FoodPlate";
        }

        private static bool IsCooker(Furniture furniture)
        {
            return furniture != null && furniture.Type == CookerType;
        }

        private void Stop(Actor actor)
        {
            Heating job;
            if (heating.TryGetValue(actor, out job))
            {
                heating.Remove(actor);
                Finish(actor, job);
            }
        }

        private static void Finish(Actor actor, Heating job)
        {
            job.Reset();
            if (actor != null && actor.UsingPoint != null && actor.UsingPoint.Parent == job.Cooker)
            {
                actor.UsingPoint = null;
                actor.AtFurniture = false;
                actor.ClearPath(fixPosition: false);
            }
        }

        private sealed class Binding
        {
            private readonly BehaviorNode node;
            private readonly Func<Actor, int> originalRun;
            private readonly Action<Actor> originalStop;
            private readonly bool originalHasStop;
            private readonly Func<Actor, int> run;
            private readonly Action<Actor> stop;

            internal Binding(CountertopCooking owner, BehaviorNode node)
            {
                this.node = node;
                originalRun = node.Run;
                originalStop = node.Stop;
                originalHasStop = node.HasStop;
                run = actor => owner.Run(actor, originalRun);
                stop = actor =>
                {
                    owner.Stop(actor);
                    if (originalHasStop)
                        originalStop(actor);
                };
                node.Run = run;
                node.Stop = stop;
                node.HasStop = true;
            }

            internal void Restore()
            {
                if (node.Run == run)
                    node.Run = originalRun;
                if (node.Stop == stop)
                {
                    node.Stop = originalStop;
                    node.HasStop = originalHasStop;
                }
            }
        }

        private sealed class Heating
        {
            internal readonly Furniture Cooker;
            private readonly Holdable meal;
            private readonly Transform motion;
            private readonly bool basket;
            private readonly bool dropDownDoor;
            private readonly string style;
            private bool reached;
            private float elapsed;
            private Transform mealParent;
            private Vector3 mealPosition;
            private Quaternion mealRotation;
            private bool mealInside;

            internal Heating(Furniture cooker, Holdable meal)
            {
                Cooker = cooker;
                this.meal = meal;
                motion = cooker.transform.Find("CookerMotion");
                style = cooker.GetReplacement(0);
                basket = style == "BasketAirFryer";
                dropDownDoor = style == "CompactToasterOven";
            }

            internal bool Step(Actor actor)
            {
                if (!IsCooker(Cooker) || Cooker.SnappedTo == null || Cooker.Broken() || motion == null ||
                    Cooker.GetReplacement(0) != style ||
                    meal == null || actor.Food != meal || actor.UsingPoint == null ||
                    actor.UsingPoint.Parent != Cooker || actor.UsingPoint.UsedBy != actor)
                    return false;

                if (!reached)
                {
                    if (actor.CurrentPath == null)
                        return false;
                    if (!actor.WalkPath())
                        return true;
                    reached = true;
                    actor.AtFurniture = true;
                    actor.TurnToFurniture();
                    actor.SetAnim(actor.UsingPoint.Animation);
                    return true;
                }

                float heatEnd = OpenCycle + Cooker.Wait;
                elapsed += Time.deltaTime * GameSettings.GameSpeed;
                bool betweenCycles = elapsed >= OpenCycle && elapsed < heatEnd;
                float cycleTime = elapsed < OpenCycle ? elapsed : Mathf.Max(0f, elapsed - heatEnd);
                float openness = Mathf.Min(Mathf.Clamp01(cycleTime / Stroke),
                    Mathf.Clamp01((OpenCycle - cycleTime) / Stroke));
                MoveFront(Mathf.SmoothStep(0f, 1f, openness));
                Cooker.IsOn = betweenCycles;

                if (elapsed >= Stroke && elapsed < heatEnd + Stroke)
                    ShowMealInCooker();
                else if (mealInside)
                    RestoreMeal();
                return elapsed < heatEnd + OpenCycle;
            }

            private void MoveFront(float open)
            {
                if (basket)
                {
                    motion.localPosition = new Vector3(0f, 0f, .153f * open);
                    return;
                }

                Vector3 hinge = dropDownDoor ? ToasterOvenHinge : MicrowaveHinge;
                motion.localRotation = dropDownDoor
                    ? Quaternion.Euler(89f * open, 0f, 0f)
                    : Quaternion.Euler(0f, 98f * open, 0f);
                motion.localPosition = hinge - motion.localRotation * hinge;
            }

            // Move the visible plate while the employee retains the native holdable and its original attachment.
            private void ShowMealInCooker()
            {
                Transform plate = meal.transform;
                if (!mealInside)
                {
                    mealParent = plate.parent;
                    mealPosition = plate.localPosition;
                    mealRotation = plate.localRotation;
                    mealInside = true;
                }
                var surface = basket ? motion : Cooker.transform;
                var center = basket ? new Vector3(0f, .105f, .015f) :
                    dropDownDoor ? new Vector3(.036f, .127f, .015f) : new Vector3(.039f, .115f, .014f);
                plate.SetPositionAndRotation(surface.TransformPoint(center), surface.rotation);
            }

            private void RestoreMeal()
            {
                if (meal != null && meal.transform.parent == mealParent)
                {
                    meal.transform.localPosition = mealPosition;
                    meal.transform.localRotation = mealRotation;
                }
                mealInside = false;
            }

            internal void Reset()
            {
                if (mealInside)
                    RestoreMeal();
                if (motion != null)
                {
                    motion.localPosition = Vector3.zero;
                    motion.localRotation = Quaternion.identity;
                }
                if (Cooker != null)
                    Cooker.IsOn = false;
            }
        }
    }
}
