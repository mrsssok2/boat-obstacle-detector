"""Make samples/clip.mp4: a 3 second clip that slides a window over the CC0 photo of a buoy in a fjord.
It is NOT real video from a boat. It only lets people try the video endpoint."""
import subprocess

import cv2
import imageio_ffmpeg

FPS, SECONDS, W, H = 15, 3, 1120, 840
photo = cv2.imread("samples/fjord_buoy.jpg")
n = FPS * SECONDS
top = 0
ffmpeg = subprocess.Popen(
    [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "samples/clip.mp4"],
    stdin=subprocess.PIPE)
for i in range(n):
    left = round((photo.shape[1] - W) * i / (n - 1))
    ffmpeg.stdin.write(photo[top:top + H, left:left + W].tobytes())
ffmpeg.stdin.close()
assert ffmpeg.wait() == 0
