# General command format
```yt-dlp -F URL``` note: remember to wrap the URL in double quotes

# Videos to download:
path: ```/Users/s3nik/Desktop/dev playground/breaking-computer-vision/10-26-2025/PRD/task-1/video-list.txt```

# EXAMPLE LOG using the command:

s3nik@seniks-Mac-Studio breaking-computer-vision % yt-dlp -F "https://www.youtube.com/watch?v=rMK_xUY7CJk" 
[youtube] Extracting URL: https://www.youtube.com/watch?v=rMK_xUY7CJk
[youtube] rMK_xUY7CJk: Downloading webpage
[youtube] rMK_xUY7CJk: Downloading tv client config
[youtube] rMK_xUY7CJk: Downloading tv player API JSON
[youtube] rMK_xUY7CJk: Downloading ios player API JSON
[youtube] rMK_xUY7CJk: Downloading player 6e4dbefe-main
WARNING: [youtube] rMK_xUY7CJk: Signature extraction failed: Some formats may be missing
         player = https://www.youtube.com/s/player/6e4dbefe/player_ias.vflset/en_US/base.js
         Please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U
WARNING: [youtube] rMK_xUY7CJk: Some web client https formats have been skipped as they are missing a url. YouTube is forcing SABR streaming for this client. See  https://github.com/yt-dlp/yt-dlp/issues/12482  for more details
[youtube] rMK_xUY7CJk: Downloading m3u8 information
[info] Available formats for rMK_xUY7CJk:
ID  EXT   RESOLUTION FPS │   FILESIZE    TBR PROTO │ VCODEC           VBR ACODEC     MORE INFO
─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
sb3 mhtml 48x27        0 │                   mhtml │ images                          storyboard
sb2 mhtml 80x45        0 │                   mhtml │ images                          storyboard
sb1 mhtml 160x90       0 │                   mhtml │ images                          storyboard
sb0 mhtml 320x180      0 │                   mhtml │ images                          storyboard
233 mp4   audio only     │                   m3u8  │ audio only           unknown    [en] Untested, Default, low
234 mp4   audio only     │                   m3u8  │ audio only           unknown    [en] Untested, Default, high => annotation: download audio
602 mp4   256x144     15 │ ~  3.48MiB    90k m3u8  │ vp09.00.10.08    90k video only Untested
269 mp4   256x144     30 │ ~  6.32MiB   163k m3u8  │ avc1.4D400C     163k video only Untested
603 mp4   256x144     30 │ ~  5.99MiB   155k m3u8  │ vp09.00.11.08   155k video only Untested
229 mp4   426x240     30 │ ~ 11.36MiB   293k m3u8  │ avc1.4D4015     293k video only Untested
604 mp4   426x240     30 │ ~ 10.42MiB   269k m3u8  │ vp09.00.20.08   269k video only Untested
230 mp4   640x360     30 │ ~ 26.68MiB   689k m3u8  │ avc1.4D401E     689k video only Untested
605 mp4   640x360     30 │ ~ 20.39MiB   526k m3u8  │ vp09.00.21.08   526k video only Untested
231 mp4   854x480     30 │ ~ 41.81MiB  1079k m3u8  │ avc1.4D401F    1079k video only Untested
606 mp4   854x480     30 │ ~ 32.99MiB   851k m3u8  │ vp09.00.30.08   851k video only Untested
232 mp4   1280x720    30 │ ~ 77.64MiB  2004k m3u8  │ avc1.64001F    2004k video only Untested
609 mp4   1280x720    30 │ ~ 59.24MiB  1529k m3u8  │ vp09.00.31.08  1529k video only Untested
270 mp4   1920x1080   30 │ ~138.84MiB  3583k m3u8  │ avc1.640028    3583k video only Untested => annotation: download 1920x1080 video
614 mp4   1920x1080   30 │ ~103.04MiB  2660k m3u8  │ vp09.00.40.08  2660k video only Untested
620 mp4   2560x1440   30 │ ~326.72MiB  8433k m3u8  │ vp09.00.50.08  8433k video only Untested
625 mp4   3840x2160   30 │ ~635.16MiB 16394k m3u8  │ vp09.00.50.08 16394k video only Untested

# Directions:
- download highest FPS available (the higher the better), ex. between 24 fps, 30 fps, 50 fps, 60 fps, 120 fps prioritize the highest one
- the lowest acceptable FPS is 24 fps but remember that your conditional logic should always optimize for the highest FPS!
- codec: prioritize H.264/avc1.640028 codec over VP9
- prioritize 1920x1080 resolution any other lower resolution
- only last resort is 480p, in the event of "having a download vs not having a download at all"

# Target file path:
- target download file path: ```/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset```

# Organization/structure:
- each instance in the dataset is made out of a video + audio
- i want you to structure it in the ex. /video dataset/video1 and /video dataset/video2, where each /videoN folder (note: N represent the appending number like 1, 2, 3, etc.) will consist of the video file and audio file
- essentially for each full video entity you're creating its dedicated children's folder that's all!
