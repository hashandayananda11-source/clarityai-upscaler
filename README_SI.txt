CLARITYAI – AI VIDEO UPSCALER (1080p)
=====================================

වැදගත්:
මෙය website source-code starter එකකි. Frontend එක සූදානම්. සැබෑ AI upscaling සඳහා
GPU සහිත server එකක FFmpeg සහ Real-ESRGAN ncnn Vulkan install කර තිබිය යුතුය.
සාමාන්‍ය shared hosting එකකින් මෙය බොහෝවිට run කළ නොහැක.

Run කරන ආකාරය (Linux GPU server):
1. Python 3.10+ සහ FFmpeg install කරන්න.
2. Real-ESRGAN ncnn Vulkan release එක install කර executable එක PATH එකට දාන්න.
3. Terminal එකේ:
   pip install -r requirements.txt
   export REALESRGAN_MODEL=realesrgan-x4plus
   uvicorn app:app --host 0.0.0.0 --port 8000
4. Browser එකෙන් server address එක open කරන්න.

සටහන්:
- Current backend implementation output එක 1920x1080 කරයි; source aspect ratio එක රැකීමට
  black padding යොදයි.
- Frame extraction එකේ frame rate 30 ලෙස set කර ඇත. Production deploy කිරීමට පෙර
  original FPS, duration, file-size limits, queue/progress tracking, authentication,
  storage cleanup සහ upload security එකතු කළ යුතුය.
- Real-ESRGAN model එක AI frame enhancement කරයි; එය නැති detail සම්පූර්ණයෙන්
  නැවත නිර්මාණය කරන බවට සහතිකයක් නැත.
- Public website එකක් deploy කිරීමට පෙර HTTPS, rate limits, file validation සහ
  upload retention/deletion policy අනිවාර්යයෙන් සකස් කරන්න.
