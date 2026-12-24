"""Membuat dasbor profil (kartu.svg dan kartu-hp.svg) sesuai waktu WIB dan data GitHub."""
import calendar, json, math, os, random, urllib.request
from collections import deque
from datetime import datetime, timedelta, timezone
from html import escape

USER = "Mihonk"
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
BIO = [f"Selamat {NAMA}! Selamat hari {HARI[now.weekday()]}.", KATA[NAMA][i], KATA[NAMA][i + 1]]

# ---------- data GitHub (kalau gagal, pakai data.json terakhir) ----------
QUERY = """query($u:String!){user(login:$u){followers{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{stargazerCount languages(first:10){edges{size node{name color}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""

def ambil(token):
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": USER})
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)["data"]["user"]
    repo = u["repositories"]
    bahasa = {}
    for n in repo["nodes"]:
        for e in n["languages"]["edges"]:
            nama, warna = e["node"]["name"], e["node"]["color"] or "#888888"
            bahasa[nama] = [bahasa.get(nama, [0])[0] + e["size"], warna]
    total = sum(v[0] for v in bahasa.values()) or 1
    top = sorted(bahasa.items(), key=lambda x: -x[1][0])[:6]
    cal = u["contributionsCollection"]["contributionCalendar"]
    return {"kontribusi": cal["totalContributions"], "repo": repo["totalCount"],
            "bintang": sum(n["stargazerCount"] for n in repo["nodes"]),
            "pengikut": u["followers"]["totalCount"],
            "minggu": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]],
            "bahasa": [[k, round(v[0] * 100 / total, 2), v[1]] for k, v in top]}

def muat_data():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        try:
            d = ambil(token)
            with open("data.json", "w", encoding="utf-8") as f:
                json.dump(d, f)
            return d
        except Exception as e:
            print("Gagal mengambil data GitHub, pakai data lama:", e)
    with open("data.json", encoding="utf-8") as f:
        return json.load(f)

DATA = muat_data()

# ---------- alat gambar ----------
def teks(x, y, t, size=15, color=None, anchor="middle", extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color or INK}" text-anchor="{anchor}" {extra}>{escape(str(t))}</text>'

def kotak(x, y, w, h, fill, r=10, sw=3, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="#111" stroke-width="{sw}" {extra}/>'

def kartu(x, y, w, h, isi):
    return f'<g transform="translate({x} {y})">{kotak(2, 2, w-4, h-4, CARD, 16, 4)}{isi}</g>'

def ketikan(parts, mid, y, cw=8.4):
    ketik, diam = 0.13, 3.0   # detik per huruf, jeda setelah selesai
    total = sum(len(t) * ketik + diam for t in parts)
    out, start = "", 0.0
    for i, t in enumerate(parts):
        n = len(t)
        end = start + n * ketik + diam
        x = mid - n * cw / 2
        times = [0.0] + [(start + k * ketik) / total for k in range(n + 1)] + [(end - 0.05) / total]
        widths = [0.0] + [k * cw for k in range(n + 1)] + [0.0]
        if i == 0:
            times, widths = times[1:], widths[1:]
        anim = (f'dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="{";".join(f"{v:.5f}" for v in times)}"')
        shown = ";".join("1" if start - 0.01 <= v * total < end - 0.06 else "0" for v in times)
        out += (f'<clipPath id="t{i}"><rect x="{x:.1f}" y="{y-20}" height="28" width="0"><animate attributeName="width" values="{";".join(f"{v:.1f}" for v in widths)}" {anim}/></rect></clipPath>'
                f'<text x="{x:.1f}" y="{y}" font-family="monospace" font-size="14" fill="#111" text-anchor="start" textLength="{n*cw:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#t{i})">{escape(t)}</text>'
                f'<rect y="{y-14}" width="2" height="18" fill="#111" opacity="0"><animate attributeName="x" values="{";".join(f"{x+v:.1f}" for v in widths)}" {anim}/><animate attributeName="opacity" values="{shown}" {anim}/></rect>')
        start = end
    return out

# ---------- isi tiap kartu (w = lebar, t = tinggi) ----------
def hero(w, t):
    mid = w / 2
    u = min(1, max(0, ((h - 18) % 24) / 11 if night else (h - 5) / 13))
    dasar = t - 100
    sx = 30 + (w - 60) * u
    sy = (1-u)**2 * dasar + 2*(1-u)*u * -40 + u*u * dasar
    bintang = "".join(f'<circle cx="{w*a:.0f}" cy="{b}" r="1.5" fill="#fff"/>' for a, b in [(.1,35),(.27,72),(.5,28),(.73,62),(.9,34)]) if night else ""
    bawah = t - 66
    return (kotak(14, 14, w-28, bawah-4, SKY, 12) + bintang
        + f'<path d="M30 {dasar}Q{mid} -40 {w-30} {dasar}" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="3 6"/>'
        + f'<g transform="translate({sx:.0f} {sy:.0f})"><circle r="19" fill="{SUN}" stroke="#111" stroke-width="3"><animate attributeName="r" values="19;22;19" dur="3s" repeatCount="indefinite"/></circle>'
          '<circle cx="-7" cy="-4" r="2"/><circle cx="7" cy="-4" r="2"/><path d="M-8 5Q0 13 8 5" fill="none" stroke="#111" stroke-width="2"/></g>'
        + f'<path d="M14 {bawah+10}V{bawah-24}Q{w*.25:.0f} {bawah-58} {mid} {bawah-20}T{w-14} {bawah-32}V{bawah+10}Z" fill="{HILL}" stroke="#111" stroke-width="3"/>'
        + teks(mid, 108, USER, 34, "#fff" if night else "#111")
        + teks(mid, 130, "Developer | Code Explorer", 14, "#fff" if night else "#111")
        + kotak(14, t-52, w-28, 38, POP) + ketikan(BIO, mid, t-28))

def aktivitas(w, t):
    d = DATA
    out = teks(18, 32, "Aktivitas GitHub", 18, anchor="start")
    angka = [(d["kontribusi"], "kontribusi setahun"), (d["repo"], "repo publik"),
             (d["bintang"], "bintang"), (d["pengikut"], "pengikut")]
    kol = (w - 36) / 4
    for k, (n, ket) in enumerate(angka):
        cx = 18 + kol * (k + .5)
        out += teks(cx, 68, "-" if n is None else n, 26) + teks(cx, 85, ket, 11)
    n = int((w - 36 + 3) // 15)
    minggu = d["minggu"][-n:]
    kosong = n - len(minggu)
    puncak = max((c for m in minggu for c in m), default=0) or 1
    x0 = (w - (n * 15 - 3)) / 2
    for k in range(n):
        hari = minggu[k - kosong] if k >= kosong else [0] * 7
        for r, c in enumerate(hari):
            warna, op = (POP, .35 + .65 * c / puncak) if c else (INK, .1)
            out += f'<rect x="{x0+k*15:g}" y="{98+r*13}" width="12" height="11" rx="2" fill="{warna}" opacity="{op:.2f}"/>'
    lebar, x = w - 36, 18
    jumlah = sum(b[1] for b in d["bahasa"]) or 1
    out += f'<clipPath id="bar"><rect x="18" y="198" width="{lebar}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">'
    for nama, persen, warna in d["bahasa"]:
        pj = lebar * persen / jumlah
        out += f'<rect x="{x:.2f}" y="198" width="{pj:.2f}" height="14" fill="{warna}"/>'
        x += pj
    out += f'</g><rect x="18" y="198" width="{lebar}" height="14" rx="7" fill="none" stroke="#111" stroke-width="2"/>'
    for k, (nama, persen, warna) in enumerate(d["bahasa"]):
        lx, ly = 24 + (k % 3) * lebar / 3, 238 + (k // 3) * 24
        out += f'<circle cx="{lx:g}" cy="{ly-4}" r="5" fill="{warna}" stroke="#111"/>' + teks(lx + 11, ly, f"{nama} {persen:.1f}%", 12, anchor="start")
    return out

def tech(w, t):
    alat = "HTML CSS JavaScript TypeScript React Next.js Tailwind Node.js Python Git GitHub VSCode".split()
    kol = 4 if w > 480 else 3
    baris = len(alat) // kol
    lw, th = (w - 32 - (kol-1)*10) / kol, (t - 62 - (baris-1)*8) / baris
    out = teks(18, 32, "Tech stack", 18, anchor="start")
    for k, a in enumerate(alat):
        x, y = 16 + (k % kol) * (lw+10), 46 + (k // kol) * (th+8)
        out += kotak(x, y, lw, th, POP) + teks(x + lw/2, y + th/2 + 5, a, 14, "#111")
    return out

def jam(w, t):
    cx, cy = w / 2, t / 2 + 4
    r = min(w / 2 - 24, t / 2 - 48)
    def jarum(sudut, panjang, tebal):
        a = math.radians(sudut)
        return f'<path d="M{cx:g} {cy:g}L{cx+panjang*math.sin(a):.1f} {cy-panjang*math.cos(a):.1f}" stroke="{INK}" stroke-width="{tebal}" stroke-linecap="round"/>'
    titik = "".join(f'<path d="M{cx:g} {cy-r+6:g}v8" stroke="{INK}" stroke-width="3" transform="rotate({k*30} {cx:g} {cy:g})"/>' for k in range(12))
    return (teks(cx, 32, "Jam", 18)
        + f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="none" stroke="#111" stroke-width="5"/>{titik}'
        + jarum((now.hour % 12 + now.minute/60) * 30, r*.52, 6) + jarum(now.minute * 6, r*.76, 4)
        + f'<path d="M{cx:g} {cy:g}v{-r*.82:.1f}" stroke="#ff4d4d" stroke-width="2"><animateTransform attributeName="transform" type="rotate" from="0 {cx:g} {cy:g}" to="360 {cx:g} {cy:g}" dur="60s" repeatCount="indefinite"/></path>'
        + teks(cx, t - 18, f"Diperbarui {now:%H:%M} WIB", 13))

def kalender(w, t):
    bulan = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(now.year, now.month)
    kol = (w - 16) / 7
    out = teks(w/2, 34, f"{bulan[now.month-1]} {now.year}", 18)
    for k, d in enumerate("Min Sen Sel Rab Kam Jum Sab".split()):
        out += teks(8 + kol*(k+.5), 66, d, 12)
    step = (t - 112) / max(len(weeks) - 1, 1)
    step = min(step, 38)
    for r, week in enumerate(weeks):
        for k, d in enumerate(week):
            if not d: continue
            x, y, ini = 8 + kol*(k+.5), 94 + r*step, d == now.day
            if ini:
                out += f'<circle cx="{x:g}" cy="{y-5:g}" r="13" fill="{POP}" stroke="#111" stroke-width="2"/>'
            out += teks(x, y, d, 13, "#111" if ini else None)
    return out

def main_ular(kol, baris, seed, langkah=450):
    """Simulasi: ular mencari makanan acak (BFS) tanpa menjebak dirinya sendiri."""
    rng = random.Random(seed)
    def tetangga(p):
        arah = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        rng.shuffle(arah)
        for dx, dy in arah:
            x, y = p[0] + dx, p[1] + dy
            if 0 <= x < kol and 0 <= y < baris:
                yield x, y
    def cari(awal, tujuan, tutup):
        asal, antre = {awal: None}, deque([awal])
        while antre:
            p = antre.popleft()
            if p == tujuan:
                jalur = []
                while p != awal:
                    jalur.append(p)
                    p = asal[p]
                return jalur[::-1]
            for q in tetangga(p):
                if q not in asal and q not in tutup:
                    asal[q] = p
                    antre.append(q)
    def maju(badan, q, makan):
        baru = [q] + badan
        if q != makan:
            baru.pop()
        return baru
    def aman(badan):          # kepala masih bisa mengejar ekor
        return cari(badan[0], badan[-1], set(badan[1:-1])) is not None
    def makanan_baru(badan):
        return rng.choice([(x, y) for x in range(kol) for y in range(baris) if (x, y) not in badan])
    awal = [(3, baris // 2), (2, baris // 2), (1, baris // 2)]
    badan = awal[:]
    makan = makanan_baru(badan)
    frame, lapar = [(badan, makan)], 0
    while len(frame) < langkah and len(badan) < kol * baris // 4:
        pilih = None
        jalur = cari(badan[0], makan, set(badan[:-1]))
        if jalur:             # coba dulu di bayangan: setelah makan masih aman?
            bayang = badan
            for q in jalur:
                bayang = maju(bayang, q, makan)
            if aman(bayang):
                pilih = jalur[0]
        if pilih is None or lapar > kol * baris:
            opsi = [q for q in tetangga(badan[0]) if q not in badan[:-1]]
            if not opsi:
                break
            pilih = next((q for q in opsi if aman(maju(badan, q, makan))), opsi[0])
        makan_kini = pilih == makan
        badan = maju(badan, pilih, makan)
        lapar = 0 if makan_kini else lapar + 1
        if makan_kini:
            makan = makanan_baru(badan)
        frame.append((badan, makan))
    return frame

def snake(w, t):
    s = 12
    kol, baris = int((w - 36) // s), int((t - 62) // s)
    x0, y0 = (w - kol * s) / 2, 46 + (t - 62 - baris * s) / 2
    frame = main_ular(kol, baris, f"{now:%Y%m%d%H}-{kol}")   # rute baru tiap jam
    n = len(frame)
    anim = f'dur="{n * .14:.2f}s" repeatCount="indefinite" calcMode="discrete"'
    def gerak(attr, nilai):   # hanya simpan saat nilainya berubah
        k = [i for i in range(n) if i == 0 or nilai[i] != nilai[i-1]]
        return (f'<animate attributeName="{attr}" {anim} keyTimes="{";".join(f"{i/n:.5f}" for i in k)}" '
                f'values="{";".join(f"{nilai[i]:g}" for i in k)}"/>')
    out = (teks(w/2, 32, "Snake 🐍", 18)
        + kotak(x0-4, y0-4, kol*s+8, baris*s+8, "none", 6, 3))
    sel = {}
    for i, (badan, _) in enumerate(frame):
        for p in badan[1:]:
            sel.setdefault(p, [0] * n)[i] = 1
    for (x, y), v in sorted(sel.items()):
        out += f'<rect x="{x0+x*s+1:g}" y="{y0+y*s+1:g}" width="10" height="10" rx="2" fill="{POP}" opacity="{v[0]}">{gerak("opacity", v)}</rect>'
    for bagian, warna, ukuran, geser in [(1, "#ff4d4d", 8, 2), (0, INK, 12, 0)]:
        titik = [f[1] if bagian else f[0][0] for f in frame]
        xs = [x0 + p[0]*s + geser for p in titik]
        ys = [y0 + p[1]*s + geser for p in titik]
        out += f'<rect x="{xs[0]:g}" y="{ys[0]:g}" width="{ukuran}" height="{ukuran}" rx="3" fill="{warna}">{gerak("x", xs)}{gerak("y", ys)}</rect>'
    return out

# ---------- susunan: (fungsi, x, y, lebar, tinggi) ----------
def simpan(nama, lebar, tinggi, susunan):
    isi = "".join(kartu(x, y, w, t, f(w, t)) for f, x, y, w, t in susunan)
    with open(nama, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" font-family="system-ui,sans-serif" font-weight="600">{isi}</svg>')

# layar lebar: dua kolom tanpa celah
simpan("kartu.svg", 840, 780, [
    (hero, 0, 0, 548, 264),      (jam, 560, 0, 280, 264),
    (aktivitas, 0, 276, 548, 280), (kalender, 560, 276, 280, 280),
    (tech, 0, 568, 548, 212),    (snake, 560, 568, 280, 212)])
# layar HP: satu kolom, tulisan tetap terbaca
simpan("kartu-hp.svg", 420, 1270, [
    (hero, 0, 0, 420, 264), (aktivitas, 0, 274, 420, 280), (tech, 0, 564, 420, 232),
    (kalender, 0, 806, 420, 250), (jam, 0, 1066, 205, 204), (snake, 215, 1066, 205, 204)])
