"""Membuat ulang kartu README sesuai waktu dan hari (WIB)."""
import calendar, math, re
from datetime import datetime, timedelta, timezone

TERKUMPUL, TARGET = 0, 3_000_000   # ubah manual
now = datetime.now(timezone(timedelta(hours=7)))   # WIB
h = now.hour + now.minute / 60

# nama: langit, matahari, bukit, kartu, tulisan, aksen
TEMA = {
 "pagi":  ("#bfe8ff", "#ffd23f", "#6cc17a", "#fff8dc", "#3b2f0b", "#ffc93c"),
 "siang": ("#6ec6ff", "#ffb100", "#3fa968", "#e3f4ff", "#0b2a45", "#4db6ff"),
 "sore":  ("#ff9e6d", "#ff5e3a", "#8a7a4f", "#ffe1cf", "#4a1f16", "#ff8a65"),
 "malam": ("#17163a", "#f4f1d0", "#2f6b52", "#2a2859", "#f5f2ff", "#bb86fc"),
}
# 14 kalimat per waktu: tiap hari tampil 2, berulang setelah seminggu
KATA = {
 "pagi": ["Seduh kopi, lalu buka editor. ☕", "Satu commit kecil untuk memulai hari.", "Kepala masih segar, gas fitur baru!",
  "Bug kemarin, ayo kita selesaikan.", "Tulis rencana dulu, baru tulis kode.", "Pagi cerah, terminal sudah menyala.",
  "Mulai dari yang kecil, asal jalan.", "Sarapan dulu sebelum debugging. 🍳", "Hari baru, branch baru. 🌱",
  "Baca dokumentasi mumpung masih segar.", "Semangat! Kode tidak menulis sendiri.", "Rapikan kode lama sebelum menambah baru.",
  "Target hari ini: satu hal selesai.", "Matahari naik, semangat ikut naik."],
 "siang": ["Istirahat sebentar, mata juga butuh. 👀", "Makan dulu, bug bisa menunggu. 🍜", "Minum air, lalu lanjut ngoding.",
  "Masih error? Baca pesannya pelan-pelan.", "Jalan sebentar, ide sering muncul.", "Simpan dulu pekerjaanmu. 💾",
  "Siang terik, kode tetap adem.", "Sudah commit? Jangan ditunda.", "Satu masalah dalam satu waktu.",
  "Console.log adalah teman setia.", "Separuh hari lewat, tetap semangat!", "Pecah tugas besar jadi kecil.",
  "Kalau buntu, coba jelaskan ke bebek. 🦆", "Lanjutkan yang tadi pagi, hampir jadi."],
 "sore": ["Waktunya commit sebelum gelap. 🌇", "Rapikan branch, lalu santai.", "Catat ide untuk besok. 📝",
  "Sore tenang, pas untuk refactor.", "Cek lagi hasil kerja hari ini.", "Push dulu, baru rebahan.",
  "Lelah itu wajar, kamu sudah berusaha.", "Teh hangat dan kode yang rapi. 🍵", "Tutup tab yang tidak perlu.",
  "Senja datang, bug mulai menyerah.", "Regangkan badan sebentar.", "Satu fitur jadi? Rayakan kecil-kecilan.",
  "Dokumentasikan sebelum lupa.", "Matahari pulang, kamu boleh santai."],
 "malam": ["Waktunya ngoding tenang. 🌙", "Sunyi, fokus, lalu jalan.", "Jangan begadang terlalu lama.",
  "Bug malam ini, solusi besok pagi.", "Simpan, commit, lalu istirahat. 😴", "Bintang menemani layar yang menyala. ✨",
  "Lampu redup, ide terang.", "Satu baris lagi... katanya.", "Kurangi kecerahan layar, sayangi mata.",
  "Proyek impian dibangun pelan-pelan.", "Error hari ini jadi pelajaran.", "Kopi malam? Pikirkan lagi.",
  "Terima kasih sudah mampir malam ini.", "Tidur cukup juga bagian dari ngoding."],
}
NAMA = "pagi" if 5 <= h < 11 else "siang" if 11 <= h < 15 else "sore" if 15 <= h < 18 else "malam"
SKY, SUN, HILL, CARD, INK, POP = TEMA[NAMA]
night = NAMA == "malam"
# setelah tengah malam masih dihitung malam yang sama
tanggal = (now - timedelta(hours=5)).date()
HARI = "Senin Selasa Rabu Kamis Jumat Sabtu Minggu".split()
i = (tanggal.toordinal() % 7) * 2
BIO = [f"Selamat {NAMA}! Selamat hari {HARI[tanggal.weekday()]}.", KATA[NAMA][i], KATA[NAMA][i + 1]]

def save(name, height, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 {height}" font-family="system-ui,sans-serif" font-weight="600">'
           f'<rect x="2" y="2" width="416" height="{height-4}" rx="16" fill="{CARD}" stroke="#111" stroke-width="4"/>{body}</svg>')
    open(name, "w", encoding="utf-8").write(svg)

def label(x, y, text, size=15, color=None):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color or INK}" text-anchor="middle">{text}</text>'

def typing(parts, y, cw=8.4):
    ketik, diam = 0.13, 3.0   # detik per huruf, jeda setelah selesai
    total = sum(len(t) * ketik + diam for t in parts)
    out, start = "", 0.0
    for i, t in enumerate(parts):
        n = len(t)
        end = start + n * ketik + diam
        x = 210 - n * cw / 2
        times = [0.0] + [(start + k * ketik) / total for k in range(n + 1)] + [(end - 0.05) / total]
        widths = [0.0] + [k * cw for k in range(n + 1)] + [0.0]
        if i == 0:
            times, widths = times[1:], widths[1:]
        anim = (f'dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="{";".join(f"{v:.5f}" for v in times)}"')
        shown = ";".join("1" if start - 0.01 <= v * total < end - 0.06 else "0" for v in times)
        out += (f'<clipPath id="t{i}"><rect x="{x:.1f}" y="{y-20}" height="28" width="0"><animate attributeName="width" values="{";".join(f"{v:.1f}" for v in widths)}" {anim}/></rect></clipPath>'
                f'<text x="{x:.1f}" y="{y}" font-family="monospace" font-size="14" fill="#111" textLength="{n*cw:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#t{i})">{t}</text>'
                f'<rect y="{y-14}" width="2" height="18" fill="#111" opacity="0"><animate attributeName="x" values="{";".join(f"{x+v:.1f}" for v in widths)}" {anim}/><animate attributeName="opacity" values="{shown}" {anim}/></rect>')
        start = end
    return out

# 1. langit dan bio
u = min(1, max(0, ((h - 18) % 24) / 11 if night else (h - 5) / 13))
sx = 30 + 360 * u
sy = (1-u)**2 * 160 + 2*(1-u)*u * -50 + u*u * 160
stars = "".join(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#fff"/>' for x, y in [(50,35),(120,65),(210,28),(300,55),(375,32)]) if night else ""
save("header.svg", 250,
    f'<rect x="14" y="14" width="392" height="170" rx="12" fill="{SKY}" stroke="#111" stroke-width="3"/>{stars}'
    f'<path d="M30 160Q210 -50 390 160" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="3 6"/>'
    f'<g transform="translate({sx:.0f} {sy:.0f})"><circle r="20" fill="{SUN}" stroke="#111" stroke-width="3"><animate attributeName="r" values="20;23;20" dur="3s" repeatCount="indefinite"/></circle>'
    f'<circle cx="-7" cy="-4" r="2"/><circle cx="7" cy="-4" r="2"/><path d="M-8 5Q0 13 8 5" fill="none" stroke="#111" stroke-width="2"/></g>'
    f'<path d="M14 184V155Q110 120 200 160T406 148V184Z" fill="{HILL}" stroke="#111" stroke-width="3"/>'
    f'<rect x="14" y="194" width="392" height="42" rx="10" fill="{POP}" stroke="#111" stroke-width="3"/>'
    + typing(BIO, 220))

# 2. tech stack
tools = "HTML CSS JavaScript TypeScript React Next.js Tailwind Node.js Python Git GitHub VSCode".split()
body = ""
for k, t in enumerate(tools):
    x, y = 20 + (k % 3) * 130, 20 + (k // 3) * 46
    body += f'<rect x="{x}" y="{y}" width="120" height="36" rx="10" fill="{POP}" stroke="#111" stroke-width="3"/>' + label(x + 60, y + 23, t, 14, "#111")
save("tech.svg", 212, body)

# 3. donasi
rp = lambda n: "Rp" + f"{n:,}".replace(",", ".")
fill = min(1, TERKUMPUL / TARGET) * 376
save("donasi.svg", 190,
    label(210, 36, "Misi: Satu Laptop Tahan Begadang 🔋", 19)
    + label(210, 66, "Idenya sudah antre, laptopnya belum ada.", 14)
    + label(210, 86, "Traktir semampumu, biar kode-kode ini punya rumah.", 14)
    + label(210, 106, "Bekas tidak apa, asal tidak pingsan di tengah ngoding.", 14)
    + f'<rect x="22" y="124" width="{fill:.0f}" height="20" rx="10" fill="{POP}"/>'
    f'<rect x="22" y="124" width="376" height="20" rx="10" fill="none" stroke="#111" stroke-width="3"/>'
    + label(210, 170, f"{rp(TERKUMPUL)} dari {rp(TARGET)}"))

# 4. jam
def hand(angle, length, width):
    a = math.radians(angle)
    return f'<path d="M210 130L{210+length*math.sin(a):.1f} {130-length*math.cos(a):.1f}" stroke="{INK}" stroke-width="{width}" stroke-linecap="round"/>'
ticks = "".join(f'<path d="M210 62V70" stroke="{INK}" stroke-width="3" transform="rotate({k*30} 210 130)"/>' for k in range(12))
save("jam.svg", 260,
    label(210, 36, "Jam", 19)
    + f'<circle cx="210" cy="130" r="76" fill="none" stroke="#111" stroke-width="5"/>{ticks}'
    + hand((now.hour % 12 + now.minute/60) * 30, 40, 6) + hand(now.minute * 6, 58, 4)
    + '<path d="M210 130V68" stroke="#ff4d4d" stroke-width="2"><animateTransform attributeName="transform" type="rotate" from="0 210 130" to="360 210 130" dur="60s" repeatCount="indefinite"/></path>'
    + label(210, 236, f"Diperbarui {now:%H:%M} WIB", 17))

# 5. kalender
bulan = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
body = label(210, 36, "Kalender", 19) + label(210, 62, f"{bulan[now.month-1]} {now.year}", 16)
for k, d in enumerate("Min Sen Sel Rab Kam Jum Sab".split()):
    body += label(48 + k*54, 92, d, 13)
weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(now.year, now.month)
for r, week in enumerate(weeks):
    for k, d in enumerate(week):
        if not d: continue
        today = d == now.day
        if today:
            body += f'<circle cx="{48+k*54}" cy="{116+r*30}" r="14" fill="{POP}" stroke="#111" stroke-width="2"/>'
        body += label(48 + k*54, 121 + r*30, d, 14, "#111" if today else None)
save("kalender.svg", 136 + len(weeks)*30, body)

# 6. snake
route = "M90 90H310V150H150V210H330V270H90Z"
snake = "".join(f'<rect x="-9" y="-9" width="18" height="18" fill="{INK}"><animateMotion dur="10s" begin="-{10 - k*0.18:.2f}s" repeatCount="indefinite" path="{route}"/></rect>' for k in range(8))
save("snake.svg", 320,
    label(210, 36, "Snake 🐍", 19)
    + f'<rect x="50" y="55" width="320" height="245" rx="8" fill="{CARD}" stroke="{POP}" stroke-width="6"/>'
    + f'<rect x="244" y="204" width="12" height="12" fill="{POP}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
    + snake)

# 7. warna kartu statistik di README
c = lambda v: v.lstrip("#")
warna = f"bg_color={c(CARD)}&title_color={c(INK)}&text_color={c(INK)}&icon_color={c(INK)}&border_color={c(POP)}"
base = "https://github-readme-stats.vercel.app/api"
stats = ('<!--STATS-->\n<div align="center">\n'
    f'  <img height="170em" src="{base}?username=Mihonk&show_icons=true&include_all_commits=true&{warna}" alt="GitHub stats" />\n'
    f'  <img height="170em" src="{base}/top-langs/?username=Mihonk&layout=compact&langs_count=6&{warna}" alt="Top languages" />\n'
    '</div>\n<!--/STATS-->')
readme = open("README.md", encoding="utf-8").read()
readme = re.sub(r"<!--STATS-->.*?<!--/STATS-->", lambda m: stats, readme, flags=re.S)
open("README.md", "w", encoding="utf-8").write(readme)
