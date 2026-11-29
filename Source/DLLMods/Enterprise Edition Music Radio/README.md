# Enterprise Edition Music Radio

Install the `Enterprise Edition Music Radio` folder under the game's `DLLMods` directory. Enable it under **Code mods**, enter a company, and open **Music Radio** from the speaker button on the bottom HUD. The source package targets the code-mod API in Software Inc. Beta 1.8.42. [Code modding guide](https://softwareinc.coredumping.com/wiki/index.php/Code_Modding)

**Previous** and **Next** select and play a track. **Play** resumes a paused track. **Shuffle** builds a randomized order and preserves the current selection. **Repeat** cycles through Off, All, and One. **Vanilla** returns control to the stock soundtrack. Closing the panel leaves the player running. The radio uses the game's **Music** volume slider. Vanilla scheduling continues in the background while its source is muted, so returning to vanilla can resume a track in progress or land in a quiet part of its schedule.

## Local playlist

In the installed copy of the mod, put tracks in `Audio/Music` and list their exact filenames in `Playlist.xml`. The filename, including its extension, appears on the radio. **Reload** rereads the list and returns to the vanilla soundtrack until you press **Play**. Use WAV, MP3, or Ogg Vorbis. Convert FLAC to a local WAV or Ogg copy for this pilot.

```xml
<Playlist>
    <Track>Track 01.wav</Track>
    <Track>Track 02.mp3</Track>
</Playlist>
```

The source package ships with an empty playlist. Keep private test audio in `Resources` and stage test copies only in an isolated install. Include only original or redistribution-cleared audio in release packages.
