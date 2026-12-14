# Berberica, sajt

Statički sajt za berbernicu Berberica (Trgovačka 30, Žarkovo). Srpski i engleski. Autor: NinexData.

## Struktura

- `src/content.py`: svi tekstovi, cene, radno vreme, paketi, recenzije (SR i EN)
- `src/articles.py`: članci za Savete (SR i EN)
- `src/build.py`: pravi sajt u folder `docs/`
- `public/`: CSS, JS, fontovi, slike, ikonice, `.htaccess`
- `docs/`: gotov sajt (GitHub Pages ga objavljuje odatle, a isti sadržaj ide i na cPanel)

## Build

```
python3 src/build.py --site https://DOMEN.rs
```

Sa `--site` sajt dobija canonical, hreflang, sitemap.xml i punu adresu slike za deljenje (Viber, Facebook). Bez `--site` linkovi su relativni i sitemap se ne pravi.

## GitHub Pages

Settings › Pages › Source: Deploy from a branch, Branch: main, folder /docs.

## Objava na cPanel

1. Pokrenuti build sa pravim domenom.
2. Sadržaj foldera `docs/` (sa `.htaccess`) spakovati u zip i otpremiti u folder domena u File Manager-u.
3. Extract, pa obrisati zip.

## Gde se šta menja

| Šta | Fajl |
|---|---|
| Cene, paketi, tekstovi, česta pitanja | src/content.py |
| Radno vreme | src/content.py (HOURS) i public/assets/site.js |
| Članci | src/articles.py i ARTICLES u src/content.py |
| Boje i izgled | public/assets/site.css |
