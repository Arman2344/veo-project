import render; from render import *
def cov(c,t):
    brain(c,W/2,1010,455,1,t,half=True)
    text(c,'مغز یا AI؟',W/2,330,190,YEL,1,'Black'); text(c,'آیا واقعاً مثل هم کار می‌کنند؟',W/2,515,68,CYAN,1,'Black')
    text(c,'پالس در زمان',300,1560,58,PINK,1,'Black'); text(c,'عدد و وزن',790,1560,58,CYAN,1,'Black')
    text(c,'از لاپیک ۱۹۰۷ تا شبکه‌های اسپایکی',W/2,1665,42,WHITE,1,'Bold')
render.SC[:]=[(0,200,cov)]; render.SUBS[:]=[]; render.PUNCH[:]=[]
cv2.imwrite('cover.png',frame(90.3)[...,:3])
