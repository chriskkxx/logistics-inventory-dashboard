from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 2  # render at 2x for crispness
W, H = 1280, 720
F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size * S)

DARK, RED, BG, PANEL, GREY = "#111111", "#C8102E", "#F3F1EE", "#FFFFFF", "#8A8A8A"

def panel(img, x, y, w, h, accent=False):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle([(x)*S, (y+3)*S, (x+w)*S, (y+h+3)*S], 10*S, fill=(0, 0, 0, 28))
    sh = sh.filter(ImageFilter.GaussianBlur(6*S))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x*S, y*S, (x+w)*S, (y+h)*S], 10*S, fill=PANEL)
    if accent:
        d.rounded_rectangle([x*S, y*S, (x+5)*S, (y+h)*S], 3*S, fill=RED)

def page(fname, title, subtitle, kpis, rows):
    img = Image.new("RGBA", (W*S, H*S), BG)
    d = ImageDraw.Draw(img)
    # header band
    d.rectangle([0, 0, W*S, 84*S], fill=DARK)
    d.rectangle([0, 84*S, W*S, 88*S], fill=RED)
    d.text((24*S, 16*S), title, font=font("Inter-SemiBold.otf", 26), fill="#FFFFFF")
    d.text((24*S, 54*S), subtitle, font=font("Inter-Regular.otf", 12), fill="#BDBDBD")
    # KPI tiles
    n = kpis
    gap, x0, total = 10, 20, 1240
    w = (total - gap*(n-1)) / n
    for i in range(n):
        panel(img, x0 + i*(w+gap), 102, w, 100, accent=True)
    # chart panels
    for (x, y, pw, ph) in rows:
        panel(img, x, y, pw, ph)
    d = ImageDraw.Draw(img)
    d.text((20*S, 706*S), "Synthetic data modeled on a luxury footwear 3PL network  |  Built in Power BI by Yinyi Zhu",
           font=font("Inter-Regular.otf", 9), fill=GREY)
    img.convert("RGB").save(fname)

page("/mnt/user-data/outputs/bg_1_overview.png", "Logistics & Inventory Performance",
     "Executive overview  |  North America 3PL network, Jan 2025 - Nov 2026", 6,
     [(20, 216, 615, 484), (645, 216, 615, 484)])
page("/mnt/user-data/outputs/bg_2_delivery.png", "Delivery & Carrier Performance",
     "On-time delivery, transit time and returns by carrier and channel", 4,
     [(20, 216, 615, 236), (645, 216, 615, 236), (20, 462, 1240, 238)])
page("/mnt/user-data/outputs/bg_3_inventory.png", "Inventory Accuracy & Inbound",
     "Cycle count accuracy, inventory aging and inbound performance from EU factories", 4,
     [(20, 216, 615, 236), (645, 216, 615, 236), (20, 462, 615, 238), (645, 462, 615, 238)])
