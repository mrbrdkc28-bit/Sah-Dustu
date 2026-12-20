# kareler + müzik -> assets/acilis  (bash acilis_video.sh dik|yan)
cd "$(dirname "$0")"; FF="$(python -c 'import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())')"; H=/c/Users/Emre/Desktop/SahDustu/app/src/main/assets/acilis; mkdir -p $H
"$FF" -y -loglevel error -framerate 30 -i acilis/f/$1_%04d.png -i acilis/ses/acilis_yilbasi.wav -t 8 -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -preset veryslow -profile:v high -crf 20 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart $H/yilbasi_$1.mp4
python -c "from PIL import Image;Image.open('acilis/f/$1_0000.png').convert('RGB').save('C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/acilis/yilbasi_$1.jpg',quality=82)"; ls -la $H
