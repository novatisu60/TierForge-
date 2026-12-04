=== TIERFORGE RPG EXPANSION v7.0.0 — KURULUM & DERLEME REHBERI ===
Hedef Surum: Minecraft 1.21.1 | NeoForge 21.1.119 | JDK 21

1) MODU DERLEME (JAR OLUSTURMA)
- Bu ZIP icerigini bir klasore cikarin.
- JDK 21 kurulu ortamda proje kokunde su komutu calistirin:
    ./gradlew build   (Windows: gradlew.bat build)
  veya GitHub deposuna yukleyerek .github/workflows/build.yml ile otomatik JAR derleyin.
- Derlenen JAR dosyasi `build/libs/tierforge-rpg-expansion-1.21.1-neoforge-7.0.0.jar` yolunda olusur.
- JAR dosyasini `.minecraft/mods/` klasorune kopyalayin.

2) MODA OZEL RESOURCE PACK KURULUMU
- `TierForge-ArcaneVisuals-ResourcePack-1.21.1-v7.0.0.zip` dosyasini acmadan dogrudan `.minecraft/resourcepacks/` klasorune atin.
- Oyun icinde Secenekler -> Kaynak Paketleri (Resource Packs) menusunden aktif edin.
- OptiFine, Polytone veya baska harici grafik modu GEREKTIRMEZ; yalnizca TierForge itemlerini etkiler.

3) UYUMLULUK NOTLARI
- Curios API (opsiyonel): Yuzuk slotlari otomatik algilanir; kurulu degilse Hotbar/Offhand calisir.
- Spell Atlas / Iron's Spellbooks (opsiyonel): Kuruluysa buyuler otomatik olarak Büyü Atlası ekranina senkronize edilir; kurulu degilse TierForge'un dahili Büyü Atlası bagimsiz ve tam islevsel olarak calisir.
