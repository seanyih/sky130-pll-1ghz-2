"""Off-grid checks, including an unchanged TT reference and a small downward step."""
from matrix import schedule,base,time
while not (base/'lo2'/'wave.raw').is_file():
    time.sleep(30)
schedule([('repeat',1,97.331,97.331),('fsnear',5,91.135),('hotmid',2,96.17),('ffmid',4,98.3719),('ssmid',3,99.137),('small',1,108.221,94.669)])
