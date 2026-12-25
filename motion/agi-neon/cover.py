"""usage: cover.py out.png"""
import sys
from scenes import *
from render import background, VIG
n = Neon(); n.clear()
for i in range(8): n.ring(540, 860, 330+i*95, RD, 5, .8-.09*i)
brain(n, 540, 520, .8, GD, 1, 1, CY); head(n, 540, 1010, 1.25, RD, 1, 1, 1)
im = np.minimum(background(1, RD)*VIG+n.bloom(1.1), 255).astype(np.uint8)
blit(im, text_img('هوش مصنوعی', 84, (255,255,255), outline=10), 540, 210)
blit(im, text_img('۵٪ احتمال *انقراض*؟', 128, (255,214,40), (255,70,80), outline=14), 540, 1440)
blit(im, text_img('نظرسنجی از ۲۷۷۸ پژوهشگر هوش مصنوعی', 50, (190,235,255), weight='Bold', outline=7), 540, 1600)
cv2.imwrite(sys.argv[1], im)
