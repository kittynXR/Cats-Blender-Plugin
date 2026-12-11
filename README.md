# CATS Blender Plugin for Blender 5.1 and newer

This is a community fork of the (Unofficial) CATS Blender Plugin.
CATS is a tool designed to shorten the steps needed to import and
optimize models into VRChat. Compatible models include: MMD, XNALara, Mixamo, Source Engine,
Unreal Engine, DAZ/Poser, Blender Rigify, Sims 2, Motion Builder, 3DS Max and potentially more.

## Download / Install

Grab the latest `cats_blender_plugin-*.zip` from the
[Releases page](https://github.com/kittynXR/Cats-Blender-Plugin/releases), then in Blender:
**Edit → Preferences → Add-ons → Install from Disk…** and pick the zip.

Starting with **CATS 5.3.0**, one ZIP works across Blender versions starting at 5.1.
If Blender disabled an older build during an upgrade, install the new ZIP manually.
The old updater only looks for releases matching Blender's exact major and minor version.

CATS checks for required Blender APIs when it loads and names any missing APIs in
the error message. New Blender releases can load CATS without a version bump.
Individual tools can still be affected by changes to Blender's behavior.

For Blender 3.6, 4.x or 5.0, see the upstream project at
[teamneoneko/Cats-Blender-Plugin](https://github.com/teamneoneko/Cats-Blender-Plugin).
