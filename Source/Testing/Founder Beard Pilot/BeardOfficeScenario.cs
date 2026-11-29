using System;
using System.Collections;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace EnterpriseEdition.Testing
{
    public sealed partial class FounderBeardPilot
    {
        private static readonly CultureInfo Invariant = CultureInfo.InvariantCulture;
        private static readonly int SeatedWork = Animator.StringToHash("Base Layer.SitStates.Work");
        private static readonly int Walk = Animator.StringToHash("Base Layer.Walk");
        private static readonly string[] OfficeMorphs = { "Jaw width", "Jaw height", "Chin forward", "Weight", "Cheeks" };
        private static readonly float[] OfficeMorphValues = { 68f, 66f, 38f, 70f, -29f };

        private IEnumerator RunOffice(string output, string phase)
        {
            bool reload = phase == "reload";
            Require(reload || phase == "save", "Unknown office phase " + phase);
            yield return new WaitForSecondsRealtime(1f);
            Directory.CreateDirectory(output);
            string saveName = "EE Beard Office " + new DirectoryInfo(output).Name;
            string savePath = Path.Combine(SaveGameManager.SaveFolder, saveName + ".sav");

            if (reload)
            {
                Require(ActorGenerator.Instance.BodyItems.ContainsKey(ItemKey), "The beard was not registered before loading the office.");
                Require(File.Exists(savePath), "The office pilot save was missing.");
                var save = SaveGame.LoadGame(savePath, build: false, canWrite: false);
                Require(SaveGameManager.LoadGame(save, null, default(SDateTime), backup: false,
                    company: true, building: true, editMode: false), "The native loader rejected the office save.");
            }
            else
            {
                Require(!File.Exists(savePath), "The office pilot save name was already used.");
                yield return SceneManager.LoadSceneAsync("Customization");
                for (int i = 0; i < 8; i++) yield return null;
                var setup = ActorCustomization.Instance;
                Require(setup != null, "The founder editor did not open for the office scenario.");
                ConfigureOfficeFounder(setup);
                GameData.CompanyName = saveName;
                GameData.StartingMoney = 500000;
                GameData.SelectedDifficulty = DifficultyValues.GetDifficulty("Beginner");
                GameData.ActiveYear = 100;
                GameData.Environment = GameData.EnvironmentType.Rural;
                GameData.IntroDone = true;
                GameSettings.DaysPerMonth = 1;
                GameData.CompanyLogo = SDFCreator.SerializeTree(setup.Logo);
                GameData.Founders = setup.GenerateActors();
                yield return SceneManager.LoadSceneAsync("MainScene");
            }

            float deadline = Time.realtimeSinceStartup + 75f;
            while (SelectorController.Instance == null || !SelectorController.Instance.DoneLoading
                || GameSettings.Instance == null || GameSettings.Instance.PreSimActive)
            {
                Require(Time.realtimeSinceStartup < deadline, "The office company did not load in time.");
                yield return null;
            }
            GameSettings.GameSpeed = 0;
            Require(GameSettings.Instance.MyCompany.Name == saveName, "The wrong office company is active.");
            var founder = GameSettings.Instance.sActorManager.Actors.Single(actor => actor.employee.Founder);
            var beard = founder.BodyItems.Single(part => part.Key == ItemKey);
            var follower = beard.GetComponent<BeardFitFollower>();
            Require(founder.employee.StyleGen.Count(part => part.Key == ItemKey) == 1, "The saved style does not contain exactly one beard.");
            var head = founder.BodyItems.Single(part => part.Type == ActorBodyItem.BodyType.Head);
            ((SkinnedMeshRenderer)head.rend).updateWhenOffscreen = true;
            ((SkinnedMeshRenderer)head.LOD1Renderer).updateWhenOffscreen = true;

            if (!reload)
            {
                var workstation = BuildBeardOffice(out var room);
                SDateTime now = SDateTime.Now();
                TimeOfDay.Instance.UpdateTime(new SDateTime(0, 10, now.Day, now.Month, now.Year));
                for (int i = 0; i < 5; i++) yield return null;
                founder.enabled = true;
                founder.MeetNow();
                founder.ClearPath(fixPosition: false);
                var seat = workstation.transform.position;
                founder.ActualPosition = new Vector3(seat.x, room.Floor * 2f, seat.z);
                founder.transform.SetPositionAndRotation(founder.ActualPosition, workstation.transform.rotation);
                founder.UpdateCurrentRoom(force: true);
                Require(founder.currentRoom == room, "The founder is outside the test office.");
                founder.AtFurniture = true;
                founder.UsingPoint = workstation;
                founder.SetVisible(true);
                founder.SetAnim(Actor.AnimationStates.Work);
                founder.AIScript.currentNode = founder.AIScript.BehaviorNodes["Dummy"];
                ShowOfficeFloor(founder);
                Pose(founder, Walk, .31f);
                founder.LOD.ForceLOD(0);
                for (int i = 0; i < 3; i++) yield return null;
                CaptureOffice(follower, output, "walk", founder, 0, 42f);
                Pose(founder, Walk, .70f);
                WriteOfficeGeometry(follower, output, "walk-stride", founder);
                Pose(founder, SeatedWork, .36f);
            }
            else
            {
                Require(founder.enabled && founder.AtFurniture && founder.UsingPoint != null
                    && founder.UsingPoint.Parent.Type == "Computer", "Reload did not restore the founder at the workstation.");
                Require(founder.CurrentAnimState == Actor.AnimationStates.Work, "Reload did not restore the work animation request.");
            }

            string state = OfficeState(founder, beard, head);
            string statePath = Path.Combine(output, "saved-founder.txt");
            if (reload)
                Require(File.ReadAllText(statePath) == state, "Reload changed the founder's beard, color, face sliders, or workstation.");
            else
                File.WriteAllText(statePath, state);
            Debug.Log(Prefix + "OFFICE " + phase + " " + state);

            if (reload)
            {
                ShowOfficeFloor(founder);
                founder.LOD.ForceLOD(0);
                founder.anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                for (int i = 0; i < 3; i++) yield return null;
                CaptureOffice(follower, output, "reloaded-as-opened", founder, 0, 42f);
            }

            // Compare the same sampled native pose across processes after checking what loaded.
            Pose(founder, SeatedWork, .36f);
            string[] views = { "-close", "-office", "-back-to-close" };
            int[] detail = { 0, 1, 0 };
            for (int i = 0; i < views.Length; i++)
            {
                founder.LOD.ForceLOD(detail[i]);
                for (int frame = 0; frame < 3; frame++) yield return null;
                CaptureOffice(follower, output, phase + views[i], founder, detail[i], 42f);
            }
            founder.LOD.ForceLOD(-1);

            var levels = founder.LOD.GetLODs();
            Require(levels[0].renderers.Contains(beard.rend) && beard.LOD1Renderer != null
                && levels[1].renderers.Contains(beard.LOD1Renderer),
                "The beard was missing from a detailed office LOD.");
            if (!reload)
            {
                var save = SaveGame.CreateSave(saveName, GameReader.NewLoadMode.Full, readOnly: false);
                Require(save.SaveNow(false, false, false, GameReader.NewLoadMode.Full), "The native office save failed.");
                deadline = Time.realtimeSinceStartup + 15f;
                while (!File.Exists(savePath) || new FileInfo(savePath).Length == 0)
                {
                    Require(Time.realtimeSinceStartup < deadline, "The office save was not written.");
                    yield return null;
                }
                Debug.Log(Prefix + "SAVEFILE " + savePath);
            }
            Debug.Log(Prefix + "OFFICE " + phase.ToUpperInvariant() + " PASS");
        }

        private static void ConfigureOfficeFounder(ActorCustomization setup)
        {
            if (setup.Female) setup.ToggleGender();
            setup.ChangeCategory(0);
            setup.ResetSliders();
            var sliders = setup.HeadSliderContent.GetComponentsInChildren<BodySliderGroup>(true)
                .SelectMany(group => group.Sliders).ToDictionary(entry => entry.Key, entry => entry.Value.Value);
            for (int i = 0; i < OfficeMorphs.Length; i++) sliders[OfficeMorphs[i]].value = OfficeMorphValues[i];
            setup.ChangeCategory(2);
            var button = setup.BodyPartContent.GetComponentsInChildren<ActorBodyItemToggle>(true)
                .Single(toggle => toggle.Prefab != null && toggle.Prefab.Key == ItemKey);
            button.OnClick();
            Require(button.ActiveItem != null && button.ActiveItem.Key == ItemKey, "The office founder could not select the new beard.");
            var tint = new Color(.42f, .28f, .205f);
            button.ActiveItem.SetColor("Beard", tint);
            foreach (var part in setup.BodyItems)
                if (part.Type == ActorBodyItem.BodyType.Hair || part.Type == ActorBodyItem.BodyType.Head)
                    part.SetColor("Hair", tint);
            setup.SaveActiveStyle();
        }

        private static InteractionPoint BuildBeardOffice(out Room room)
        {
            var settings = GameSettings.Instance;
            var plot = settings.PlayerPlots.First();
            var center = new Vector2(Mathf.Round(plot.Center.x), Mathf.Round(plot.Center.z));
            var corners = new[] { new Vector2(-3, -3), new Vector2(3, -3), new Vector2(3, 3), new Vector2(-3, 3) };
            var edges = corners.Select(offset => new WallEdge(center + offset, 0)).ToArray();
            settings.sRoomManager.AllSegments.AddRange(edges);
            room = BuildController.Instance.MakeRoom(edges, 0, null, clone: false, dust: false);
            settings.sRoomManager.AddRoom(room);
            var desk = PlaceOfficeFurniture(room, ObjectDatabase.Instance.GetFurniture("Desk"),
                new Vector3(center.x, 0, center.y), null);
            var chair = ObjectDatabase.Instance.GetAllFurnitureComponents().First(item =>
                item.Type == "Chair" && item.IsPurchasable() && item.IsUnlocked() && item.DoesSnapTo("AtTable"));
            PlaceOfficeFurniture(room, chair.gameObject, Vector3.zero, desk.SnapPoints.First(point => point.Name == "AtTable"));
            var computer = PlaceOfficeFurniture(room, ObjectDatabase.Instance.GetFurniture("Old Computer"),
                Vector3.zero, desk.SnapPoints.First(point => point.Name == "OnTable"));
            computer.UpdateComputerChair(true);
            Require(computer.ComputerChair != null, "The test computer did not find its snapped chair.");
            return computer.InteractionPoints.First(point => point.MainAction);
        }

        private static Furniture PlaceOfficeFurniture(Room room, GameObject prefab, Vector3 position, SnapPoint snap)
        {
            Require(prefab != null, "A stock test office furnishing was missing.");
            Quaternion rotation = Quaternion.identity;
            if (snap != null)
            {
                position = snap.FixPosition(prefab.GetComponent<Furniture>());
                rotation = snap.transform.rotation;
            }
            var placed = FurnitureBuilder.MakeFurn(position, rotation, room, null, null, 0f, false, snap,
                prefab, 0f, true, out _);
            Require(placed != null, "Could not place " + prefab.name);
            return placed;
        }

        private static string OfficeState(Actor founder, ActorBodyItem beard, ActorBodyItem head)
        {
            string shapes = string.Join(",", OfficeMorphs.Select(name => name + "=" + head.GetBlendValue(name).ToString("F2", Invariant)));
            for (int i = 0; i < OfficeMorphs.Length; i++)
                Require(Mathf.Abs(head.GetBlendValue(OfficeMorphs[i]) - OfficeMorphValues[i]) < .05f, "The office lost the founder morph " + OfficeMorphs[i]);
            return "actor=" + founder.DID + " workstation=" + founder.UsingPoint.Parent.DID
                + " beard=" + beard.Key + " color=" + ColorUtility.ToHtmlStringRGB(beard.GetColor("Beard")) + " " + shapes;
        }

        private static void Pose(Actor founder, int state, float time)
        {
            Require(founder.anim.HasState(0, state), "A native animation state was missing.");
            founder.anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            founder.anim.speed = 0f;
            founder.anim.Play(state, 0, time);
            founder.anim.Update(0f);
        }

        private static void ShowOfficeFloor(Actor founder)
        {
            GameSettings.Instance.ActiveFloor = founder.Floor;
            GameSettings.WallsDown = GameSettings.WallState.Low;
            GameSettings.Instance.sRoomManager.ChangeFloor();
            founder.currentRoom.UpdateVisibility();
        }

        private static void WriteOfficeGeometry(BeardFitFollower fit, string output, string name, Actor founder, int lod = 0)
        {
            Require(fit.Refresh(), "Could not bind the beard to the office founder for " + name);
            var toActor = founder.transform.worldToLocalMatrix;
            var head = lod == 1 ? fit.AlternateHeadWorld : fit.HeadWorld;
            var beard = lod == 1 ? fit.AlternateBeardWorld : fit.BeardWorld;
            int[] alternateTriangles = null;
            if (lod == 1)
            {
                var alternate = (SkinnedMeshRenderer)founder.BodyItems.Single(part => part.Type == ActorBodyItem.BodyType.Head).LOD1Renderer;
                alternateTriangles = alternate.sharedMesh.GetTriangles(0);
            }
            using (var writer = new BinaryWriter(File.Create(Path.Combine(output, name + "-geometry.bin"))))
            {
                WritePositions(writer, head.Select(v => toActor.MultiplyPoint3x4(v)).ToArray());
                WritePositions(writer, beard.Select(v => toActor.MultiplyPoint3x4(v)).ToArray());
                if (alternateTriangles != null)
                {
                    writer.Write(alternateTriangles.Length);
                    foreach (int index in alternateTriangles) writer.Write(index);
                }
            }
        }

        private static void CaptureOffice(BeardFitFollower fit, string output, string name, Actor founder, int lod, float yaw)
        {
            WriteOfficeGeometry(fit, output, name, founder, lod);
            var source = CameraScript.Instance.mainCam;
            var camera = new GameObject("Office beard review camera").AddComponent<Camera>();
            camera.CopyFrom(source);
            camera.enabled = false;
            camera.orthographic = true;
            camera.nearClipPlane = .03f;
            camera.farClipPlane = 20f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.20f, .23f, .25f);
            var bounds = new Bounds(fit.HeadWorld[0], Vector3.zero);
            foreach (var vertex in fit.HeadWorld) bounds.Encapsulate(vertex);
            Vector3 front = Quaternion.AngleAxis(yaw, Vector3.up) * founder.transform.forward;
            Vector3 center = bounds.center + Vector3.down * (lod == 0 ? .025f : .23f);
            camera.transform.SetPositionAndRotation(center + front * (lod == 0 ? 1.16f : 2.1f) + Vector3.up * (lod == 0 ? .12f : .85f), Quaternion.identity);
            camera.transform.rotation = Quaternion.LookRotation(center - camera.transform.position, Vector3.up);
            camera.orthographicSize = lod == 0 ? .25f : .82f;
            var lamp = new GameObject("Office beard review light").AddComponent<Light>();
            lamp.type = LightType.Directional;
            lamp.intensity = 1.0f;
            lamp.transform.rotation = Quaternion.LookRotation(-front + Vector3.down * .65f + camera.transform.right * .35f);
            var frame = RenderTexture.GetTemporary(880, 880, 24, RenderTextureFormat.ARGB32);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(880, 880, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = frame;
                camera.Render();
                RenderTexture.active = frame;
                pixels.ReadPixels(new Rect(0, 0, 880, 880), 0, 0, false);
                pixels.Apply();
                File.WriteAllBytes(Path.Combine(output, name + ".png"), pixels.EncodeToPNG());
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(frame);
                Destroy(pixels);
                Destroy(lamp.gameObject);
                Destroy(camera.gameObject);
            }
        }
    }
}
