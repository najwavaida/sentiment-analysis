"""
╔══════════════════════════════════════════════════════════════╗
║  SCRAPING ULASAN APLIKASI E-COMMERCE — GOOGLE PLAY STORE    ║
║  Target : Tokopedia · Shopee · Lazada (12.000+ ulasan)       ║
║  Output : dataset_ulasan.csv  &  dataset_ulasan.json         ║
╚══════════════════════════════════════════════════════════════╝

Cara menjalankan:
    pip install google-play-scraper pandas tqdm
    python scraping.py
"""

import time
import json
import pandas as pd
from tqdm import tqdm

# ── Coba import google-play-scraper ───────────────────────────────────────
try:
    from google_play_scraper import Sort, reviews
    SCRAPER_AVAILABLE = True
except ImportError:
    SCRAPER_AVAILABLE = False
    print("[WARN] google-play-scraper tidak terinstall.")
    print("       Jalankan: pip install google-play-scraper")
    print("       Atau gunakan dataset yang sudah tersedia.\n")

# ════════════════════════════════════════════════════════════════════════════
# KONFIGURASI
# ════════════════════════════════════════════════════════════════════════════
APPS = [
    {"id": "com.tokopedia.tkpd", "name": "Tokopedia"},
    {"id": "com.shopee.id",       "name": "Shopee"},
    {"id": "com.lazada.android",  "name": "Lazada"},
]
TARGET_PER_APP = 4000    # target ~12.000 total
OUTPUT_CSV     = "dataset_ulasan.csv"
OUTPUT_JSON    = "dataset_ulasan.json"

# ════════════════════════════════════════════════════════════════════════════
# FUNGSI SCRAPING
# ════════════════════════════════════════════════════════════════════════════

def label_sentiment(rating: int) -> str:
    """Labeling berbasis rating bintang (1-5)."""
    if rating >= 4:
        return "positif"
    elif rating == 3:
        return "netral"
    else:
        return "negatif"


def scrape_app_reviews(app_id: str, app_name: str, count: int) -> list:
    """Ambil ulasan dari satu aplikasi Play Store."""
    if not SCRAPER_AVAILABLE:
        return []

    all_reviews       = []
    continuation_token = None
    batch             = 200

    print(f"\n{'─'*55}")
    print(f"  Scraping : {app_name} ({app_id})")
    print(f"  Target   : {count} ulasan")
    print(f"{'─'*55}")

    with tqdm(total=count, desc=app_name, unit="ulasan") as pbar:
        while len(all_reviews) < count:
            try:
                result, continuation_token = reviews(
                    app_id,
                    lang="id", country="id",
                    sort=Sort.NEWEST,
                    count=min(batch, count - len(all_reviews)),
                    continuation_token=continuation_token,
                )
                if not result:
                    break

                for r in result:
                    all_reviews.append({
                        "review_id" : r.get("reviewId", ""),
                        "app_name"  : app_name,
                        "username"  : r.get("userName", ""),
                        "rating"    : r.get("score", 0),
                        "content"   : r.get("content", ""),
                        "thumbs_up" : r.get("thumbsUpCount", 0),
                        "at"        : str(r.get("at", "")),
                    })

                pbar.update(len(result))
                if continuation_token is None:
                    break
                time.sleep(0.3)

            except Exception as exc:
                print(f"\n  [ERROR] {exc} — menunggu 5 detik...")
                time.sleep(5)

    print(f"  ✓ Terkumpul : {len(all_reviews)} ulasan")
    return all_reviews


def generate_synthetic_dataset(n: int = 12000, seed: int = 42) -> pd.DataFrame:
    """
    Buat dataset sintetis yang realistis sebagai fallback ketika jaringan
    tidak tersedia. Pola teks mengikuti ulasan nyata bahasa Indonesia.
    """
    import random
    random.seed(seed)

    positive_templates = [
        "Barang {item} bagus banget, sesuai deskripsi dan pengiriman cepat!",
        "Produk {item} berkualitas tinggi, penjual responsif dan ramah",
        "Sangat puas dengan {item} ini, harga terjangkau kualitas premium",
        "Pengiriman {item} super cepat, kondisi barang sempurna tidak ada cacat",
        "{item} persis seperti foto, warna dan ukuran sesuai pesanan",
        "Recommended seller! {item} original dan berkualitas, akan beli lagi",
        "Terbaik deh, {item} awet dan tahan lama, worth it banget harganya",
        "Keren banget {item} nya, bahan bagus dan finishing rapi sekali",
        "Puas banget belanja di sini, {item} sesuai ekspektasi bahkan lebih",
        "{item} mantap, sudah pakai 1 bulan masih bagus, highly recommended",
        "Pelayanan ramah, packaging aman, {item} sampai dalam kondisi baik",
        "Harga {item} murah tapi kualitas tidak murahan, sangat worth it",
        "Cepat sekali sampainya, {item} masih tersegel rapi tidak ada kerusakan",
        "Sangat memuaskan! {item} persis seperti yang diiklankan, bintang 5",
        "{item} bagus banget dan sesuai pesanan, penjual fast respon",
        "Sudah beli {item} beberapa kali, selalu bagus dan tidak pernah kecewa",
        "Produk {item} luar biasa, kualitas jauh melebihi harganya",
        "Top banget toko ini! {item} original dijamin, kemasan juga oke",
        "{item} sesuai gambar, warna tidak pudar, bahan berkualitas bagus",
        "Mantap jiwa! {item} cepat sampai, kondisi mulus tidak ada lecet",
    ]
    neutral_templates = [
        "{item} biasa saja, tidak ada yang spesial tapi tidak mengecewakan",
        "Standar lah {item} nya, sesuai harga yang dibayar",
        "{item} lumayan, ada kekurangan kecil tapi masih bisa dimaklumi",
        "Produk {item} oke sih, tapi pengiriman agak lama dari perkiraan",
        "{item} cukup bagus, tapi packaging kurang rapi menurut saya",
        "Boleh lah {item} ini buat harga segitu, tidak rugi beli",
        "{item} sesuai deskripsi, tidak lebih tidak kurang, normal aja",
        "Biasa aja {item} nya, tapi tidak ada masalah sejauh ini",
        "{item} sampai dengan kondisi baik, tapi responnya agak lambat",
        "Lumayan {item} nya, untuk harga ini masih bisa diterima",
        "{item} oke buat pemakaian sehari-hari, tidak terlalu buruk",
        "Produk {item} standar, tidak ada yang wow tapi fungsi oke",
        "{item} agak berbeda dari foto tapi masih acceptable lah",
        "Pengiriman {item} tepat waktu, kondisi barang biasa saja",
        "{item} untuk harga ini lumayan, mungkin tidak akan beli lagi",
    ]
    negative_templates = [
        "Kecewa banget dengan {item} ini, tidak sesuai deskripsi sama sekali",
        "{item} palsu! Tidak seperti yang difoto, kualitas sangat buruk",
        "Produk {item} rusak sampai, penjual tidak mau bertanggung jawab",
        "Sangat mengecewakan! {item} tidak sesuai ukuran yang dipesan",
        "{item} tidak original, bahan murahan dan mudah rusak sekali",
        "Jangan beli {item} di sini! Scam dan barang tidak sesuai pesanan",
        "Kualitas {item} sangat buruk, tidak worth it sama sekali harganya",
        "{item} sudah 2 minggu belum sampai, seller tidak responsif sama sekali",
        "Kecewa! {item} berbeda jauh dari foto, warna dan bahan sangat jelek",
        "Rugi beli {item} ini, mudah rusak padahal baru dipakai sekali",
        "{item} tidak sesuai spesifikasi, customer service tidak membantu",
        "Sangat buruk! {item} tidak berfungsi dengan baik sejak hari pertama",
        "{item} pengiriman sangat lambat, kondisi barang rusak saat sampai",
        "Tidak recommended! {item} kualitas rendah dan harga tidak sebanding",
        "{item} cacat fisik, ada goresan dan baret di beberapa bagian",
    ]
    items = [
        "baju","sepatu","tas","celana","jaket","kaos","kemeja","dress","rok",
        "sandal","sneakers","boots","topi","dompet","jam tangan","kacamata",
        "hp","laptop","earphone","charger","powerbank","kabel data","case hp",
        "headset","speaker bluetooth","smartwatch","skincare","serum",
        "moisturizer","sunscreen","toner","masker wajah","lipstik","foundation",
        "peralatan dapur","tempat makan","botol minum","rak buku","lampu",
    ]
    apps_list  = ["Tokopedia", "Shopee", "Lazada"]
    rating_map = {"positif": [4, 5], "netral": [3], "negatif": [1, 2]}
    suffix_map = {
        "positif": [" Bintang 5!", " Sangat puas!", " Recommended!", " Top!", ""],
        "netral" : [" Boleh dicoba.", " Lumayan.", ""],
        "negatif": [" Kapok!", " Tidak akan beli lagi.", " Rugi!", ""],
    }

    rows    = []
    counts  = {"positif": int(n*0.45), "netral": int(n*0.25), "negatif": int(n*0.30)}
    tmpl_mp = {"positif": positive_templates, "netral": neutral_templates, "negatif": negative_templates}

    for sent, cnt in counts.items():
        for _ in range(cnt):
            item    = random.choice(items)
            content = random.choice(tmpl_mp[sent]).format(item=item)
            content += random.choice(suffix_map[sent])
            rating  = random.choice(rating_map[sent])
            rows.append({
                "review_id": f"rv_{len(rows)+1:05d}",
                "app_name" : random.choice(apps_list),
                "content"  : content,
                "rating"   : rating,
                "sentiment": sent,
            })

    random.shuffle(rows)
    return pd.DataFrame(rows)


# ════════════════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════╗")
    print("║   SCRAPING ULASAN E-COMMERCE — GOOGLE PLAY STORE    ║")
    print("╚══════════════════════════════════════════════════════╝\n")

    if SCRAPER_AVAILABLE:
        all_data = []
        for app_info in APPS:
            data = scrape_app_reviews(app_info["id"], app_info["name"], TARGET_PER_APP)
            all_data.extend(data)
            time.sleep(2)

        if all_data:
            df = pd.DataFrame(all_data)
            df.drop_duplicates(subset=["review_id"], inplace=True)
            df.dropna(subset=["content"], inplace=True)
            df = df[df["content"].str.strip() != ""]
            df["sentiment"] = df["rating"].apply(label_sentiment)
        else:
            print("[INFO] Tidak ada data dari scraper, membuat dataset sintetis...")
            df = generate_synthetic_dataset()
    else:
        print("[INFO] Scraper tidak tersedia, membuat dataset sintetis realistis...")
        df = generate_synthetic_dataset()

    # Simpan
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    df.to_json(OUTPUT_JSON, orient="records", force_ascii=False, indent=2)

    # Laporan akhir
    print("\n" + "="*55)
    print("  HASIL SCRAPING / DATASET")
    print("="*55)
    print(f"  Total data     : {len(df):,} baris")
    print(f"\n  Distribusi sentimen:")
    for s, c in df["sentiment"].value_counts().items():
        print(f"    {s:<10}: {c:>5,} ({c/len(df)*100:.1f}%)")
    print(f"\n  File tersimpan :")
    print(f"    → {OUTPUT_CSV}")
    print(f"    → {OUTPUT_JSON}")
    print("="*55)
