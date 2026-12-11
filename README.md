# Hazreti Ali: Hayatı, Öğütleri, Cenkleri (Ziya Şakir) — AI Video Serisi

Ziya Şakir'in **Hazreti Ali: Hayatı, Öğütleri, Cenkleri** kitabının önemli başlıkları için **Remotion** + **edge-tts** + **fotorealistik hareketli AI video** üretim hattı.

## Bölümler
1. `Bolum01_DogumuVeCocuklugu` — Doğumu, Çocukluğu ve Resulullah'ın Himayesi
2. `Bolum02_HicretGecesiVeFedakarlik` — Hicret Gecesi ve Eşsiz Fedakârlık
3. `Bolum03_HzFatimaVeAileSaadeti` — Hz. Fatıma ile Evliliği ve Mütevazı Yuva
4. `Bolum04_BedirVeUhudCenkleri` — Bedir ve Uhud Cenkleri — Allah'ın Aslanı
5. `Bolum05_HendekCengiAmrIleMubareze` — Hendek Cengi — Amr bin Abdüved ile Mübareze
6. `Bolum06_HayberKalesininFethi` — Hayber Kalesi'nin Fethi — Hayber Fatihi
7. `Bolum07_IlimKapisiVeOgutleri` — İlim Kapısı ve Hikmetli Öğütleri
8. `Bolum08_HalifelikAdaletVeSehadeti` — Halifelik Dönemi, Adalet ve Şehadeti

## Kurulum & Çalıştırma

### 1. Türkçe Seslendirme, Altyazı ve Manifest Üretimi
```bash
npm run generate:assets
```

### 2. Gerçek İnsan Niteliğinde Hareketli Video Kliplerini Üretme
`inference.sh` (`belt`) CLI ile Veo 3.1 / Kling v4 / Seedance 2.5 kullanarak tüm sahnelerin `.mp4` kliplerini üretin:
```bash
npx skills add belt-sh/cli
belt login
python3 scripts/generate_videos.py --provider belt --model google/veo-3-1
```
Ardından `npm run generate:assets` komutunu tekrar çalıştırarak mevcut video haritasını güncelleyin.

### 3. Tüm Bölümleri 1080p MP4 Olarak Render Alma
```bash
npm run render:all
```
Tek bir bölümü render almak için:
```bash
python3 scripts/render_all.py --chapter 1
```
