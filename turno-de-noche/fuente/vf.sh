# tempo for the narrator; the caller on the phone is lower and slower
for f in voice/$1_*.wav; do b=$(basename $f .wav); case $b in 4_03|4_05|4_07) af="asetrate=24000*0.80,aresample=24000,atempo=1.12";; *) af="atempo=1.12";; esac; ffmpeg -v error -y -i $f -af "$af" vf/$b.wav; done
