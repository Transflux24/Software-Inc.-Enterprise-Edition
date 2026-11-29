using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnterpriseEdition.MusicRadio
{
    public sealed class MusicRadioMod : ModMeta
    {
        public override string Name { get { return "Enterprise Edition Music Radio"; } }

        public override void ConstructOptionsScreen(RectTransform parent, bool inGame)
        {
        }
    }

    public sealed class MusicRadio : ModBehaviour
    {
        private const string PlaylistFile = "Playlist.xml";
        private const string MusicFolder = "Audio/Music/";
        private const int RepeatAll = 1;
        private const int RepeatOne = 2;

        private readonly List<string> tracks;
        private readonly List<int> order;
        private int position;
        private int repeat;
        private bool shuffle;
        private bool playing;
        private bool paused;
        private AudioClip pendingClip;
        private float loadDeadline;
        private AudioSource output;
        private AudioSource stockOutput;
        private bool stockWasMuted;
        private HUD hud;
        private RadioPanel panel;
        private string status;

        internal bool HasTracks { get { return order.Count > 0; } }
        internal bool RadioActive { get { return playing || paused || pendingClip != null; } }
        internal bool IsLoading { get { return pendingClip != null; } }
        internal string TransportLabel { get { return playing ? "Pause" : "Play"; } }
        internal string ShuffleLabel { get { return shuffle ? "Shuffle on" : "Shuffle off"; } }
        internal string RepeatLabel
        {
            get { return repeat == RepeatOne ? "Repeat one" : repeat == RepeatAll ? "Repeat all" : "Repeat off"; }
        }
        internal string TrackName { get { return HasTracks ? tracks[order[position]] : "No tracks"; } }
        internal string Status { get { return status; } }

        public MusicRadio()
        {
            tracks = new List<string>();
            order = new List<int>();
        }

        public override void OnActivate()
        {
            ReloadPlaylist();
        }

        public override void OnDeactivate()
        {
            Release();
        }

        private void OnDestroy()
        {
            Release();
        }

        private void Update()
        {
            HUD current = HUD.Instance;
            if (current != hud || (current == null && panel != null))
            {
                if (panel != null || hud != null) UseVanilla();
                ClearPanel();
                hud = current;
            }
            if (panel == null && current != null && current.DefaultBottomPanels.Length > 0 &&
                current.BottomPanels.Count > 0 && GlobalSearchPanel.Instance != null && WindowManager.Instance != null)
            {
                panel = new RadioPanel(this, current);
            }

            if (pendingClip != null)
            {
                if (pendingClip.loadState == AudioDataLoadState.Loaded && pendingClip.samples > 0)
                    StartLoadedTrack();
                else if (pendingClip.loadState == AudioDataLoadState.Failed || Time.realtimeSinceStartup >= loadDeadline)
                    LoadFailed();
            }
            else if (playing && !output.isPlaying)
            {
                if (repeat == RepeatOne)
                    output.Play();
                else if (position + 1 < order.Count || repeat == RepeatAll)
                    MoveTrack(1);
                else
                {
                    StopPlayback();
                    SetStatus("End of playlist. Vanilla music active.");
                }
            }
        }

        internal void ReloadPlaylist()
        {
            StopPlayback();
            tracks.Clear();
            string status = "Vanilla music active";
            int ignored = 0;
            try
            {
                XMLParser.XMLNode playlist = ParentMod.LoadXMLFile(PlaylistFile);
                if (playlist == null || playlist.Name != "Playlist")
                    throw new InvalidOperationException("Expected a Playlist root element.");
                foreach (XMLParser.XMLNode entry in playlist.Children)
                {
                    string file = entry.Name == "Track" ? entry.Value : null;
                    if (!IsSupportedFile(file))
                    {
                        ignored++;
                        continue;
                    }
                    tracks.Add(file);
                }
                if (tracks.Count == 0)
                    status = ignored == 0 ? "Add tracks to Playlist.xml" : "Use WAV, MP3, or Ogg in Playlist.xml";
                else if (ignored > 0)
                    status = "Skipped " + ignored + " unsupported playlist entries";
            }
            catch (Exception error)
            {
                tracks.Clear();
                Debug.LogWarning("Enterprise Edition Music Radio could not read Playlist.xml: " + error.Message);
                status = "Could not read Playlist.xml";
            }
            SetOrder(-1);
            SetStatus(status);
        }

        internal void TogglePlayback()
        {
            if (!HasTracks || IsLoading) return;
            if (playing)
            {
                output.Pause();
                playing = false;
                paused = true;
                SetStatus("Paused");
            }
            else if (paused)
            {
                output.UnPause();
                paused = false;
                playing = true;
                SetStatus("Playing");
            }
            else
            {
                LoadSelectedTrack();
            }
        }

        internal void MoveTrack(int step)
        {
            if (!HasTracks) return;
            position = (position + step + order.Count) % order.Count;
            LoadSelectedTrack();
        }

        internal void ToggleShuffle()
        {
            shuffle = !shuffle;
            SetOrder(HasTracks ? order[position] : -1);
            RefreshPanel();
        }

        internal void CycleRepeat()
        {
            repeat = (repeat + 1) % 3;
            if (output != null) output.loop = repeat == RepeatOne;
            RefreshPanel();
        }

        internal void UseVanilla()
        {
            StopPlayback();
            if (HasTracks) SetStatus("Vanilla music active");
        }

        private void SetOrder(int currentTrack)
        {
            order.Clear();
            for (int i = 0; i < tracks.Count; i++) order.Add(i);
            if (shuffle)
            {
                for (int i = order.Count - 1; i > 0; i--)
                {
                    int swap = UnityEngine.Random.Range(0, i + 1);
                    int track = order[swap];
                    order[swap] = order[i];
                    order[i] = track;
                }
                if (currentTrack >= 0)
                {
                    int index = order.IndexOf(currentTrack);
                    order[index] = order[0];
                    order[0] = currentTrack;
                }
            }
            position = currentTrack >= 0 ? order.IndexOf(currentTrack) : 0;
        }

        private void LoadSelectedTrack()
        {
            ReleaseClips();
            try
            {
                string file = TrackName.Replace("%", "%25").Replace("#", "%23");
                pendingClip = ParentMod.LoadAudio(MusicFolder + file);
                if (pendingClip == null)
                {
                    LoadFailed();
                    return;
                }
                loadDeadline = Time.realtimeSinceStartup + 20f;
                SetStatus("Loading");
            }
            catch (Exception error)
            {
                Debug.LogWarning("Enterprise Edition Music Radio loader: " + error.Message);
                LoadFailed();
            }
        }

        private void StartLoadedTrack()
        {
            UISoundFX manager = UISoundFX.Instance;
            if (manager == null || manager.MusicChannel == null || AudioManager.Music == null)
            {
                StopPlayback();
                SetStatus("Music system unavailable");
                return;
            }
            if (output == null)
            {
                output = gameObject.AddComponent<AudioSource>();
                output.playOnAwake = false;
                output.spatialBlend = 0f;
                output.outputAudioMixerGroup = AudioManager.Music;
            }
            if (stockOutput != manager.MusicChannel)
            {
                RestoreStock();
                stockOutput = manager.MusicChannel;
                stockWasMuted = stockOutput.mute;
                stockOutput.mute = true;
            }
            output.clip = pendingClip;
            pendingClip = null;
            output.loop = repeat == RepeatOne;
            output.Play();
            playing = true;
            SetStatus("Playing");
        }

        private void LoadFailed()
        {
            Debug.LogWarning("Enterprise Edition Music Radio could not load " + TrackName);
            StopPlayback();
            SetStatus("Track unavailable. Try Next or Reload.");
        }

        private void StopPlayback()
        {
            ReleaseClips();
            RestoreStock();
        }

        private void ReleaseClips()
        {
            playing = false;
            paused = false;
            if (pendingClip != null) Destroy(pendingClip);
            pendingClip = null;
            if (output == null) return;
            output.Stop();
            if (output.clip != null) Destroy(output.clip);
            output.clip = null;
        }

        private void RestoreStock()
        {
            if (stockOutput != null) stockOutput.mute = stockWasMuted;
            stockOutput = null;
        }

        private void Release()
        {
            StopPlayback();
            ClearPanel();
            if (output != null) Destroy(output);
            output = null;
            hud = null;
        }

        private void ClearPanel()
        {
            if (panel == null) return;
            panel.Dispose();
            panel = null;
        }

        private void SetStatus(string message)
        {
            status = message;
            RefreshPanel();
        }

        private void RefreshPanel()
        {
            if (panel != null) panel.Refresh();
        }

        private static bool IsSupportedFile(string file)
        {
            if (string.IsNullOrEmpty(file) || file.Trim() != file ||
                file.IndexOfAny(new[] { '/', '\\', ':', '*', '?', '"', '<', '>', '|', '\r', '\n' }) >= 0)
                return false;
            return file.EndsWith(".wav", StringComparison.OrdinalIgnoreCase) ||
                file.EndsWith(".mp3", StringComparison.OrdinalIgnoreCase) ||
                file.EndsWith(".ogg", StringComparison.OrdinalIgnoreCase);
        }
    }
}
