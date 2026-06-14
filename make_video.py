"""
Trecelo Marketing Video Generator
Produces: trecelo-marketing.gif  (high-quality animated GIF)
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import imageio
import os
import math

# ── Paths ──────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
SS     = os.path.join(BASE, "screenshots")
OUT    = os.path.join(BASE, "trecelo-marketing.gif")

# ── Brand colours ──────────────────────────────────────────────────────
INDIGO      = (99,  102, 241)
INDIGO_DARK = (79,  70,  229)
EMERALD     = (16,  185, 129)
AMBER       = (245, 158, 11)
ROSE        = (244, 63,  94)
WHITE       = (255, 255, 255)
DARK        = (15,  23,  42)
GRAY        = (100, 116, 135)
LIGHT_BG    = (248, 250, 252)

# ── Canvas size ────────────────────────────────────────────────────────
W, H = 1280, 720

# ── Font helpers ───────────────────────────────────────────────────────
def font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, size)
            except: pass
    return ImageFont.load_default()

# ── Drawing helpers ────────────────────────────────────────────────────
def rounded_rect(draw, xy, radius, fill, outline=None, outline_width=2):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill,
                           outline=outline, width=outline_width)

def pill(draw, x, y, text, bg, fg, fsize=18):
    f = font(fsize)
    bb = draw.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    pad = 14
    rounded_rect(draw, (x, y, x + tw + pad*2, y + fsize + 12), radius=20, fill=bg)
    draw.text((x + pad, y + 6), text, font=f, fill=fg)

def centered_text(draw, y, text, f, color, shadow=False):
    bb = draw.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    x = (W - tw) // 2
    if shadow:
        draw.text((x+2, y+2), text, font=f, fill=(0,0,0,60))
    draw.text((x, y), text, font=f, fill=color)

def gradient_bg(size, top, bottom):
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(size[1]):
        t = y / size[1]
        r = int(top[0]*(1-t) + bottom[0]*t)
        g = int(top[1]*(1-t) + bottom[1]*t)
        b = int(top[2]*(1-t) + bottom[2]*t)
        draw.line([(0,y),(size[0],y)], fill=(r,g,b))
    return img

def load_screenshot(name, target_w=None, target_h=None, crop_top=0):
    path = os.path.join(SS, name)
    if not os.path.exists(path):
        return None
    img = Image.open(path).convert("RGB")
    if crop_top:
        img = img.crop((0, crop_top, img.width, img.height))
    if target_w and target_h:
        ratio = min(target_w/img.width, target_h/img.height)
        nw, nh = int(img.width*ratio), int(img.height*ratio)
        img = img.resize((nw, nh), Image.LANCZOS)
        out = Image.new("RGB", (target_w, target_h), LIGHT_BG)
        out.paste(img, ((target_w-nw)//2, (target_h-nh)//2))
        return out
    return img

def browser_chrome(draw, x, y, w, url, dark=False):
    bg   = (26,  35, 50)  if dark else (241, 245, 249)
    dot1 = (239, 68, 68)
    dot2 = (234,179, 8)
    dot3 = (34, 197, 94)
    url_bg = (51,65,85) if dark else (255,255,255)
    h_bar = 36
    rounded_rect(draw, (x, y, x+w, y+h_bar), radius=0, fill=bg)
    # dots
    for i, c in enumerate([dot1, dot2, dot3]):
        cx = x + 18 + i*18
        draw.ellipse((cx-5, y+13, cx+5, y+23), fill=c)
    # url bar
    url_x = x + 70
    url_w = w - 140
    rounded_rect(draw, (url_x, y+8, url_x+url_w, y+28), radius=6, fill=url_bg)
    uf = font(11)
    uc = (148,163,184) if dark else (100,116,135)
    draw.text((url_x+10, y+11), url, font=uf, fill=uc)
    return h_bar

def stat_card(draw, x, y, w, h, num, label, accent):
    rounded_rect(draw, (x,y,x+w,y+h), radius=12, fill=WHITE, outline=(226,232,240), outline_width=1)
    # accent left bar
    draw.rounded_rectangle([x,y,x+4,y+h], radius=2, fill=accent)
    fn = font(28, bold=True)
    fl = font(13)
    draw.text((x+18, y+12), str(num),  font=fn, fill=DARK)
    draw.text((x+18, y+46), label,     font=fl, fill=GRAY)

def add_logo_bar(draw, x, y):
    f = font(14, bold=True)
    draw.text((x, y), "⬡ Trecelo", font=font(18, bold=True), fill=WHITE)

# ══════════════════════════════════════════════════════════════════════
# SCENE BUILDERS  — each returns a list of PIL frames
# ══════════════════════════════════════════════════════════════════════

def ease_out(t): return 1 - (1-t)**3
def ease_in_out(t): return t*t*(3-2*t)

def make_frames(scene_fn, n=18):
    return [scene_fn(i/max(n-1,1)) for i in range(n)]

# ── Scene 0 · INTRO / Title ────────────────────────────────────────────
def scene_intro(n=30):
    frames = []
    for i in range(n):
        t = i / max(n-1, 1)
        img = gradient_bg((W,H), (15,23,42), (30,41,59))
        draw = ImageDraw.Draw(img)

        # orb glow
        orb = Image.new("RGBA", (W,H), (0,0,0,0))
        od = ImageDraw.Draw(orb)
        r = int(340 + 20*math.sin(t*math.pi))
        od.ellipse((W-r-80, -r//2, W-80+r, r//2+60), fill=(99,102,241,35))
        img = Image.alpha_composite(img.convert("RGBA"), orb).convert("RGB")
        draw = ImageDraw.Draw(img)

        # logo icon
        et = ease_out(min(t*3, 1))
        icon_y = int(200 - 30*(1-et))
        icon_alpha = int(255*et)
        icon_box = (W//2-32, icon_y, W//2+32, icon_y+64)
        draw.rounded_rectangle(icon_box, radius=16, fill=INDIGO)
        draw.text((W//2-16, icon_y+14), "≡", font=font(36, bold=True), fill=WHITE)

        # headline
        et2 = ease_out(max(0, min((t-0.2)*2.5, 1)))
        hy = int(290 - 20*(1-et2))
        f1 = font(64, bold=True)
        f2 = font(26)
        f3 = font(16)
        centered_text(draw, hy,   "Trecelo",                   f1, WHITE, shadow=True)
        centered_text(draw, hy+78, "Sample Tracking for Modern Manufacturers", f2, (148,163,184))

        # sub tags
        et3 = ease_out(max(0, min((t-0.5)*3, 1)))
        ty = int(420 - 10*(1-et3))
        tags = [("  Buyers  ", INDIGO, WHITE), ("  Makers  ", (51,65,85), (148,163,184)), ("  Brands  ", (30,41,59), (148,163,184))]
        total_w = 0
        for txt, _, _ in tags:
            bb = draw.textbbox((0,0), txt, font=font(15))
            total_w += bb[2]-bb[0] + 40
        total_w += 20*(len(tags)-1)
        sx = (W - total_w) // 2
        for txt, bg, fg in tags:
            bb = draw.textbbox((0,0), txt, font=font(15))
            tw = bb[2]-bb[0]+40
            rounded_rect(draw, (sx, ty, sx+tw, ty+36), radius=18, fill=bg)
            draw.text((sx+20, ty+9), txt, font=font(15), fill=fg)
            sx += tw + 20

        # bottom tagline
        et4 = ease_out(max(0, min((t-0.7)*4, 1)))
        draw.text((0,0), "", font=font(14), fill=WHITE) # warmup
        centered_text(draw, 490, "From draft to approved — faster than ever.", font(18), (71,85,105))

        frames.append(img)
    return frames


# ── Scene 1 · DASHBOARD screenshot ────────────────────────────────────
def scene_dashboard(n=40):
    ss = load_screenshot("dashboard.png")
    frames = []
    for i in range(n):
        t = i / max(n-1, 1)
        img = gradient_bg((W,H), (248,250,252), (241,245,249))
        draw = ImageDraw.Draw(img)

        # label on left
        et = ease_out(min(t*2, 1))
        lx = int(-320 + 320*et)
        draw.rounded_rectangle((lx, 40, lx+260, 100), radius=14, fill=INDIGO)
        draw.text((lx+20, 55), "Live Dashboard", font=font(22, bold=True), fill=WHITE)

        # stat chips
        stats = [("8","Total Samples",INDIGO),("3","Approved",EMERALD),("3","Pending",AMBER),("1","Rejected",ROSE)]
        chip_x = lx
        for j,(num,lbl,col) in enumerate(stats):
            et2 = ease_out(max(0, min((t-0.1*j)*3,1)))
            cy = int(120 + 20*(1-et2))
            rounded_rect(draw, (chip_x, cy, chip_x+240, cy+72), radius=14, fill=WHITE, outline=(226,232,240))
            draw.line([(chip_x, cy+14),(chip_x, cy+58)], fill=col, width=4)
            draw.text((chip_x+16, cy+10), num, font=font(28,bold=True), fill=DARK)
            draw.text((chip_x+16, cy+44), lbl, font=font(13), fill=GRAY)
            chip_x = lx  # stack vertically instead
            cy_offset = 120 + j*84
            et2 = ease_out(max(0, min((t-0.08*j)*2.5,1)))
            cy2 = int(cy_offset + 20*(1-et2))
            rounded_rect(draw, (lx, cy2, lx+240, cy2+72), radius=14, fill=WHITE, outline=(226,232,240))
            draw.line([(lx, cy2+14),(lx, cy2+58)], fill=col, width=4)
            draw.text((lx+16, cy2+10), num, font=font(28,bold=True), fill=DARK)
            draw.text((lx+16, cy2+44), lbl, font=font(13), fill=GRAY)

        # screenshot panel (right)
        if ss:
            pw, ph = 860, 580
            px, py = W-pw-20, (H-ph)//2
            # shadow
            shadow = Image.new("RGBA",(W,H),(0,0,0,0))
            sd = ImageDraw.Draw(shadow)
            sd.rounded_rectangle((px+6,py+6,px+pw+6,py+ph+6), radius=16, fill=(0,0,0,40))
            img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
            draw = ImageDraw.Draw(img)

            panel = Image.new("RGB",(pw, ph+36), (241,245,249))
            pd = ImageDraw.Draw(panel)
            chrome_h = browser_chrome(pd, 0, 0, pw,
                "sample-tracking-qzpe.onrender.com/dashboard")
            thumb = ss.resize((pw, int(ss.height * pw/ss.width)), Image.LANCZOS)
            crop = thumb.crop((0,0,pw,ph))
            panel.paste(crop, (0, chrome_h))

            et_ss = ease_out(max(0, min((t-0.1)*2, 1)))
            offset_x = int(80*(1-et_ss))
            img.paste(panel, (px+offset_x, py))
            draw = ImageDraw.Draw(img)

        # caption
        centered_text(draw, H-46, "Real-time analytics · Brand carousel · Status charts", font(15), GRAY)
        frames.append(img)
    return frames


# ── Scene 2 · SAMPLE LIST ─────────────────────────────────────────────
def scene_sample_list(n=36):
    ss = load_screenshot("sample-list.png")
    frames = []
    for i in range(n):
        t = i / max(n-1, 1)
        img = gradient_bg((W,H), (15,23,42), (30,41,59))
        draw = ImageDraw.Draw(img)

        # heading
        et = ease_out(min(t*2, 1))
        hy = int(50 - 20*(1-et))
        draw.text((60, hy), "Sample", font=font(52, bold=True), fill=WHITE)
        draw.text((60, hy+60), "Management", font=font(52, bold=True), fill=INDIGO)
        draw.text((60, hy+128), "Search · Filter · Export in one click", font=font(18), fill=(100,116,135))

        # feature pills
        features = [("🔍 Smart Search", 0.3), ("📊 Status Filters", 0.45), ("📥 PDF & Excel Export", 0.6)]
        for j,(txt,delay) in enumerate(features):
            et2 = ease_out(max(0, min((t-delay)*3,1)))
            fy = int(280 + j*52 + 20*(1-et2))
            rounded_rect(draw, (60, fy, 60+260, fy+38), radius=10, fill=(30,41,59))
            draw.line([(60,fy+8),(60,fy+30)], fill=INDIGO, width=3)
            draw.text((70, fy+10), txt, font=font(15), fill=(203,213,225))

        # screenshot right
        if ss:
            pw, ph = 820, 540
            px, py = W-pw-30, (H-ph)//2
            et_ss = ease_out(max(0, min((t-0.15)*2,1)))
            ox = int(60*(1-et_ss))
            shadow = Image.new("RGBA",(W,H),(0,0,0,0))
            sd = ImageDraw.Draw(shadow)
            sd.rounded_rectangle((px+ox+8,py+8,px+ox+pw+8,py+ph+8), radius=16, fill=(0,0,0,70))
            img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
            draw = ImageDraw.Draw(img)
            panel = Image.new("RGB",(pw,ph+36),(26,35,50))
            pd = ImageDraw.Draw(panel)
            browser_chrome(pd,0,0,pw,"sample-tracking-qzpe.onrender.com/samples", dark=True)
            thumb = ss.resize((pw, int(ss.height*pw/ss.width)), Image.LANCZOS)
            crop = thumb.crop((0,0,pw,ph))
            panel.paste(crop,(0,36))
            img.paste(panel,(px+ox,py))
            draw = ImageDraw.Draw(img)

        centered_text(draw, H-42, "10 samples per page · Instant search · Role-filtered results", font(14),(71,85,105))
        frames.append(img)
    return frames


# ── Scene 3 · SAMPLE DETAIL ───────────────────────────────────────────
def scene_sample_detail(n=36):
    ss = load_screenshot("sample-detail.png")
    frames = []
    for i in range(n):
        t = i / max(n-1, 1)
        img = gradient_bg((W,H),(248,250,252),(241,245,249))
        draw = ImageDraw.Draw(img)

        et = ease_out(min(t*2,1))
        lx = int(-300+300*et)

        draw.text((lx+20, 48), "Sample", font=font(46,bold=True), fill=DARK)
        draw.text((lx+20, 100),"Detail View", font=font(46,bold=True), fill=INDIGO)
        draw.text((lx+20, 160),"Every spec in one place.", font=font(18), fill=GRAY)

        specs = [("Front & Back Images","📷",INDIGO,0.2),
                 ("Challenge Photos","⚠️",AMBER,0.32),
                 ("Tech Documents","📄",(59,130,246),0.44),
                 ("Status: Approved","✓",EMERALD,0.56),
                 ("Yarn & GSM Specs","🧵",(168,85,247),0.68)]
        for j,(txt,icon,col,delay) in enumerate(specs):
            et2 = ease_out(max(0,min((t-delay)*3,1)))
            sy = int(210+j*50+18*(1-et2))
            rounded_rect(draw,(lx+20,sy,lx+300,sy+40),radius=10,fill=WHITE,outline=(226,232,240))
            draw.line([(lx+20,sy+8),(lx+20,sy+32)],fill=col,width=3)
            draw.text((lx+32,sy+11),f"{icon} {txt}",font=font(14),fill=DARK)

        if ss:
            pw,ph = 800,520
            px,py = W-pw-30,(H-ph)//2
            et_ss = ease_out(max(0,min((t-0.12)*2,1)))
            ox = int(50*(1-et_ss))
            shadow = Image.new("RGBA",(W,H),(0,0,0,0))
            sd = ImageDraw.Draw(shadow)
            sd.rounded_rectangle((px+ox+6,py+6,px+ox+pw+6,py+ph+6),radius=16,fill=(0,0,0,40))
            img = Image.alpha_composite(img.convert("RGBA"),shadow).convert("RGB")
            draw = ImageDraw.Draw(img)
            panel = Image.new("RGB",(pw,ph+36),LIGHT_BG)
            pd = ImageDraw.Draw(panel)
            browser_chrome(pd,0,0,pw,"sample-tracking-qzpe.onrender.com/samples/AE-2024-001")
            thumb = ss.resize((pw,int(ss.height*pw/ss.width)),Image.LANCZOS)
            crop  = thumb.crop((0,0,pw,ph))
            panel.paste(crop,(0,36))
            img.paste(panel,(px+ox,py))
            draw = ImageDraw.Draw(img)

        centered_text(draw,H-42,"Front · Back · Challenge images · Spec docs · Status badge",font(14),GRAY)
        frames.append(img)
    return frames


# ── Scene 4 · BUYERS & BRANDS ─────────────────────────────────────────
def scene_buyers_brands(n=36):
    ss_b = load_screenshot("buyer-list.png")
    ss_br = load_screenshot("brand-list.png")
    frames = []
    for i in range(n):
        t = i / max(n-1,1)
        img = gradient_bg((W,H),(15,23,42),(22,33,53))
        draw = ImageDraw.Draw(img)

        et = ease_out(min(t*2,1))
        hy = int(50-20*(1-et))
        draw.text((60,hy),"Buyers &",font=font(50,bold=True),fill=WHITE)
        draw.text((60,hy+58),"Brands",font=font(50,bold=True),fill=EMERALD)
        draw.text((60,hy+120),"Full stakeholder control",font=font(18),fill=(100,116,135))

        roles = [("👤 Buyer","Sees only their brand's samples",(30,58,138),(219,234,254)),
                 ("🏷️ Brand","Logo · Country · Style count",(6,78,59),(209,250,229)),
                 ("🔐 Admin","Full system access",(88,28,135),(243,232,255))]
        for j,(role,desc,bg,fg) in enumerate(roles):
            et2 = ease_out(max(0,min((t-0.15*j)*2.5,1)))
            ry = int(260+j*80+20*(1-et2))
            rounded_rect(draw,(60,ry,340,ry+68),radius=12,fill=bg)
            draw.text((76,ry+10),role,font=font(16,bold=True),fill=fg)
            draw.text((76,ry+34),desc,font=font(13),fill=fg)

        # dual screenshot
        if ss_b and ss_br:
            for k,(ss,url,xoff) in enumerate([(ss_b,"…/buyers",0),(ss_br,"…/brands",320)]):
                pw,ph = 440,320
                px = W-880+xoff
                py = (H-ph)//2
                et_ss = ease_out(max(0,min((t-0.1-k*0.12)*2,1)))
                ox = int(40*(1-et_ss))
                rot = int(-2+k*4)
                panel = Image.new("RGB",(pw,ph+36),(26,35,50))
                pd = ImageDraw.Draw(panel)
                browser_chrome(pd,0,0,pw,url,dark=True)
                thumb = ss.resize((pw,int(ss.height*pw/ss.width)),Image.LANCZOS)
                crop  = thumb.crop((0,0,pw,ph))
                panel.paste(crop,(0,36))
                panel = panel.rotate(rot, expand=False, fillcolor=(26,35,50))
                shadow = Image.new("RGBA",(W,H),(0,0,0,0))
                sd = ImageDraw.Draw(shadow)
                sd.rounded_rectangle((px+ox+6,py+6,px+ox+pw+6,py+ph+36+6),radius=14,fill=(0,0,0,60))
                img = Image.alpha_composite(img.convert("RGBA"),shadow).convert("RGB")
                img.paste(panel,(px+ox,py))
                draw = ImageDraw.Draw(img)

        centered_text(draw,H-42,"Role-based access · Brand logos · Country flags · Bulk assignments",font(14),(71,85,105))
        frames.append(img)
    return frames


# ── Scene 5 · CLOSING CTA ─────────────────────────────────────────────
def scene_cta(n=40):
    frames = []
    for i in range(n):
        t = i / max(n-1,1)
        img = gradient_bg((W,H),(79,70,229),(49,46,129))

        # orbs
        orb = Image.new("RGBA",(W,H),(0,0,0,0))
        od  = ImageDraw.Draw(orb)
        r1  = int(300+15*math.sin(t*math.pi*2))
        od.ellipse((-50,-50,r1,r1),fill=(99,102,241,40))
        r2  = int(250+10*math.cos(t*math.pi*2))
        od.ellipse((W-r2,H-r2,W+50,H+50),fill=(16,185,129,30))
        img = Image.alpha_composite(img.convert("RGBA"),orb).convert("RGB")
        draw = ImageDraw.Draw(img)

        # logo
        et = ease_out(min(t*2,1))
        ly = int(130-20*(1-et))
        lbox = (W//2-36,ly,W//2+36,ly+72)
        draw.rounded_rectangle(lbox,radius=18,fill=(255,255,255,60))
        draw.text((W//2-18,ly+16),"≡",font=font(38,bold=True),fill=WHITE)

        # headline
        et2 = ease_out(max(0,min((t-0.15)*2.5,1)))
        centered_text(draw, int(230-20*(1-et2)), "Start Tracking Today.", font(60,bold=True), WHITE, shadow=True)

        et3 = ease_out(max(0,min((t-0.3)*2.5,1)))
        centered_text(draw, int(308-10*(1-et3)),
            "Join 200+ garment manufacturers using Trecelo",
            font(22), (199,210,254))

        # URL badge
        et4 = ease_out(max(0,min((t-0.5)*3,1)))
        uy = int(390-14*(1-et4))
        url_txt = "sample-tracking-qzpe.onrender.com"
        uf = font(18)
        ub = draw.textbbox((0,0),url_txt,font=uf)
        uw = ub[2]-ub[0]+48
        ux = (W-uw)//2
        rounded_rect(draw,(ux,uy,ux+uw,uy+46),radius=23,fill=(255,255,255,30))
        draw.rounded_rectangle((ux,uy,ux+uw,uy+46),radius=23,outline=(255,255,255,60),width=1)
        draw.text((ux+24,uy+11),url_txt,font=uf,fill=WHITE)

        # CTA button
        et5 = ease_out(max(0,min((t-0.65)*3,1)))
        btn_w, btn_h = 320, 56
        bx = (W-btn_w)//2
        by = int(470-16*(1-et5))
        pulse = 0.5+0.5*math.sin(t*math.pi*3)
        glow_r = int(btn_w//2+20+8*pulse)
        glow = Image.new("RGBA",(W,H),(0,0,0,0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse((bx+btn_w//2-glow_r,by+btn_h//2-glow_r//2,
                    bx+btn_w//2+glow_r,by+btn_h//2+glow_r//2),
                   fill=(255,255,255,18))
        img = Image.alpha_composite(img.convert("RGBA"),glow).convert("RGB")
        draw = ImageDraw.Draw(img)
        rounded_rect(draw,(bx,by,bx+btn_w,by+btn_h),radius=28,fill=WHITE)
        bt = "Get Started Free →"
        bf = font(20,bold=True)
        bb2 = draw.textbbox((0,0),bt,font=bf)
        btw = bb2[2]-bb2[0]
        draw.text((bx+(btn_w-btw)//2,by+16),bt,font=bf,fill=INDIGO_DARK)

        # tagline
        et6 = ease_out(max(0,min((t-0.8)*4,1)))
        centered_text(draw,H-60,"No credit card · 14-day free trial · Cancel anytime",
                      font(15),(167,139,250))

        frames.append(img)
    return frames


# ══════════════════════════════════════════════════════════════════════
# ASSEMBLE & EXPORT
# ══════════════════════════════════════════════════════════════════════
print("🎬 Generating Trecelo marketing video...")

all_frames = []

print("  Scene 1/5 — Intro title screen")
all_frames += scene_intro(30)

print("  Scene 2/5 — Dashboard overview")
all_frames += scene_dashboard(40)

print("  Scene 3/5 — Sample list")
all_frames += scene_sample_list(36)

print("  Scene 4/5 — Sample detail")
all_frames += scene_sample_detail(36)

print("  Scene 5/5 — Buyers, brands & closing CTA")
all_frames += scene_buyers_brands(36)
all_frames += scene_cta(40)

print(f"  Total frames: {len(all_frames)}")

# Resize to 960×540 for file-size balance
out_w, out_h = 960, 540
resized = [f.resize((out_w,out_h), Image.LANCZOS) for f in all_frames]

# Build durations: scene transitions hold a touch longer
fps = 24
dur = 1000//fps  # ms per frame

print(f"  Saving GIF → {OUT}")
imageio.mimsave(
    OUT,
    [frame for frame in resized],
    format="GIF",
    duration=dur,
    loop=0,
)

size_mb = os.path.getsize(OUT)/1024/1024
print(f"✅ Done! {OUT}")
print(f"   Size : {size_mb:.1f} MB")
print(f"   Frames: {len(resized)}  •  Duration: {len(resized)*dur/1000:.1f}s  •  FPS: {fps}")
