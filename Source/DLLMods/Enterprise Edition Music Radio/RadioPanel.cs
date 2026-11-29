using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace EnterpriseEdition.MusicRadio
{
    internal sealed class RadioPanel
    {
        private readonly MusicRadio radio;
        private readonly HUD hud;
        private readonly MainBottomButton launcher;
        private GUIWindow window;
        private Text trackName;
        private Text status;
        private Button play;
        private Button previous;
        private Button next;
        private Button shuffle;
        private Button repeat;
        private Button vanilla;

        internal RadioPanel(MusicRadio radio, HUD hud)
        {
            this.radio = radio;
            this.hud = hud;
            string group = hud.DefaultBottomPanels[hud.DefaultBottomPanels.Length - 1].parent.name;
            launcher = hud.AddBottomButton(group, "Music Radio", "Open the music player", ObjectDatabase.GetIcon("Speaker"));
            launcher.Button.onClick.AddListener(ToggleWindow);
        }

        private void ToggleWindow()
        {
            if (window != null)
            {
                window.Toggle(false);
                return;
            }

            window = WindowManager.SpawnWindow();
            window.NonLocTitle = "Music Radio";
            window.OnlyHide = true;
            window.StartHidden = false;
            window.IgnoreBuildMode = true;
            window.ShowCentered = true;
            window.MinSize = new Vector2(360f, 158f);
            window.GetComponent<RectTransform>().sizeDelta = window.MinSize;
            if (window.SizeButton != null) window.SizeButton.SetActive(false);

            GameObject display = new GameObject("Track display", typeof(RectTransform), typeof(Image));
            Image background = display.GetComponent<Image>();
            background.color = new Color32(22, 29, 32, 255);
            background.raycastTarget = false;
            WindowManager.AddElementToWindow(display, window, new Rect(10, 8, 340, 52), new Rect());
            trackName = AddLabel(new Rect(20, 10, 320, 28), 16, new Color32(180, 235, 207, 255));
            trackName.resizeTextForBestFit = true;
            trackName.resizeTextMinSize = 10;
            trackName.resizeTextMaxSize = 16;
            status = AddLabel(new Rect(20, 38, 320, 17), 12, new Color32(192, 207, 204, 255));

            previous = AddButton("Previous", new Rect(10, 67, 106, 25), delegate { radio.MoveTrack(-1); });
            play = AddButton("Play", new Rect(121, 67, 118, 25), radio.TogglePlayback);
            next = AddButton("Next", new Rect(244, 67, 106, 25), delegate { radio.MoveTrack(1); });
            shuffle = AddButton("Shuffle off", new Rect(10, 97, 82, 25), radio.ToggleShuffle);
            repeat = AddButton("Repeat off", new Rect(97, 97, 82, 25), radio.CycleRepeat);
            vanilla = AddButton("Vanilla", new Rect(184, 97, 82, 25), radio.UseVanilla);
            AddButton("Reload", new Rect(271, 97, 79, 25), radio.ReloadPlaylist);

            Refresh();
            window.Show(true, true);
            window.ShowCentered = false;
        }

        internal void Refresh()
        {
            if (window == null) return;
            trackName.text = radio.TrackName;
            status.text = radio.Status;
            play.GetComponentInChildren<Text>().text = radio.TransportLabel;
            shuffle.GetComponentInChildren<Text>().text = radio.ShuffleLabel;
            repeat.GetComponentInChildren<Text>().text = radio.RepeatLabel;
            play.interactable = radio.HasTracks && !radio.IsLoading;
            previous.interactable = radio.HasTracks;
            next.interactable = radio.HasTracks;
            shuffle.interactable = radio.HasTracks;
            repeat.interactable = radio.HasTracks;
            vanilla.interactable = radio.RadioActive;
        }

        internal void Dispose()
        {
            if (launcher != null)
            {
                launcher.Button.onClick.RemoveListener(ToggleWindow);
                if (GlobalSearchPanel.Instance != null) GlobalSearchPanel.Instance.RemoveSearchItem(launcher);
                if (hud != null) hud.BottomButtons.Remove(launcher);
                Object.Destroy(launcher.gameObject);
            }
            if (window != null) Object.Destroy(window.gameObject);
        }

        private Text AddLabel(Rect rectangle, int size, Color color)
        {
            Text label = WindowManager.SpawnLabel();
            label.fontSize = size;
            label.alignment = TextAnchor.MiddleLeft;
            label.color = color;
            label.supportRichText = false;
            label.raycastTarget = false;
            WindowManager.AddElementToWindow(label.gameObject, window, rectangle, new Rect());
            return label;
        }

        private Button AddButton(string label, Rect rectangle, UnityAction action)
        {
            Button button = WindowManager.SpawnButton();
            button.GetComponentInChildren<Text>().text = label;
            button.onClick.AddListener(action);
            WindowManager.AddElementToWindow(button.gameObject, window, rectangle, new Rect());
            return button;
        }
    }
}
