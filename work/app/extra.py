"""Probe near the high-frequency, low-headroom SS corner and near the middle FS tuning voltage."""
from matrix import schedule,base,time
while not (base/'small'/'wave.raw').is_file():
    time.sleep(30)
schedule([('fsmid',5,100.47327),('hotnear',2,99.6931)])
