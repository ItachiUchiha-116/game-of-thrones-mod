===============================================================================
  LIVE WALLPAPER UPLOAD FOLDER (Game of Thrones Opera GX Mod)
===============================================================================

WHERE TO PUT YOUR 2 VIDEOS:
Drop your video files RIGHT INTO THIS FOLDER:
    d:\MASTER-Ahish-FIles\ahish\opera gx mod\live_uploads\

REQUIRED FILENAMES:
    live1.mp4   (or .webm, .mov, .mkv, .m4v)  --> Live Wallpaper 1
    live2.mp4   (or .webm, .mov, .mkv, .m4v)  --> Live Wallpaper 2

THEN RUN THIS SINGLE COMMAND:
    python sync_live_wallpapers.py

WHAT IT DOES AUTOMATICALLY:
1. Converts your videos to muted VP9 .webm (<= 1920x1080) inside:
       gxmods\documentation\Mod_Template\wallpaper\live\
2. Extracts the required first_frame JPEG thumbnail for each video.
3. Adds both live wallpapers to manifest.json (while keeping themes completely
   separate from wallpapers!).
4. Keeps your raw uploads safely here so they don't bloat the mod package.

Prefer a YouTube link? Just paste the link(s) in chat and I can guide you or
help prepare them once downloaded!
