# Leftover Cleanup - Gelistirme Dokumani

## 1. Dokumanin Amaci

Bu dokuman, Windows uzerinde kaldirilmis veya kaldirilacak bir uygulamanin sistemde biraktigi leftoverlari tespit eden Python projesi icin yonlendirici gelistirme plani sunar.

Ana hedef, bir uninstaller yazmak degil; uygulama kaldirildiktan sonra sistemde kalan izleri dusuk false positive ile tespit eden moduler, gelistirilebilir ve guvenli bir analiz araci olusturmaktir.

Bu dokuman:

- Projenin hedeflerini ve sinirlarini tanimlar
- Hangi alanlarin taranacagini listeler
- Kurulum dizininin leftover sayilmamasi icin kurallari belirler
- Moduler mimari ve gelistirme ilkelerini tanimlar
- MVP kapsamini ve sonraki asamalari netlestirir

## 2. Goals

- Windows sistemlerde uygulama kaynakli leftoverlari tespit etmek
- Dosya sistemi, registry, task, service ve startup kalintilarini raporlamak
- Kurulum dizinini ve bilinen shared alanlari leftover olarak isaretlememek
- Kullaniciya riskli tarama alanlari icin acik secim sunmak
- Bulgulari confidence seviyesi ile siniflandirmak
- Ilk surumde read-only ve raporlama odakli calismak
- Projeyi moduler yapida gelistirip, sonradan yeni tarama modulleri eklemeyi kolaylastirmak

## 3. Non-Goals

- Uygulamayi uninstall etmek
- Ilk surumde otomatik silme yapmak
- Sistem capinda her iz kaydini leftover saymak
- Tum olasi Windows artefact alanlarini varsayilan olarak taramak
- Shared component, cache veya forensic artefact alanlarini agresif sekilde temizleme adayi gostermek
- Tek dosyali, buyuk ve bakimi zor bir script yazmak

## 4. Urun Prensipleri

### 4.1 Modulerlik Zorunludur

Proje tek dosyaya yigilmamalidir. Her ana sorumluluk ayri modul veya paket altinda toplanmalidir.

Kurallar:

- CLI, tarama mantigi, registry erisimi, dosya sistemi taramasi, eslesme mantigi, confidence scoring ve raporlama birbirinden ayrilmalidir
- Ortak veri modelleri merkezi bir yerde tanimlanmalidir
- Yeni bir tarama kaynagi eklendiginde mevcut modullerin icine daginik sekilde kod eklemek yerine yeni bir scanner modulu yazilabilmelidir
- Her modul tek bir ana sorumluluk tasimalidir

### 4.2 Read-Only Varsayimi

MVP read-only calismalidir. Arac bulgu uretir, varsayilan olarak silme veya registry degisikligi yapmaz.

### 4.3 Dusuk False Positive Onceligi

Bu proje icin en kritik kalite metrigi kapsam buyuklugu degil, yanlis tespitlerin dusuk tutulmasidir.

### 4.4 Acik Risk Iletisimi

`Documents`, `Downloads`, `Pictures`, OneDrive benzeri kullanici veri alanlari varsayilan olarak kapali olmali; tarama acilmadan once kullaniciya false positive riski acikca belirtilmelidir.

## 5. Kapsam

### 5.1 MVP Kapsami

- Win32 agirlikli uygulama leftover tespiti
- Dosya sistemi taramasi
- Registry taramasi
- Startup/task/service izlerinin taranmasi
- Kurulum dizini tespiti ve haric tutulmasi
- Bulgularin confidence seviyesi ile raporlanmasi
- Komut satiri arayuzu

### 5.2 Ikinci Asama Adaylari

- MSIX / Microsoft Store uygulamalari icin daha derin destek
- GUI
- Export formatlari: JSON, CSV, HTML
- Silme workflow'u icin ayrik bir review mode

## 6. Kullanici Girdileri

Arac, kullanicidan asagidaki bilgileri alabilmelidir:

- `app_name`
- `publisher` (opsiyonel ama guclu sinyal)
- `exe_name` (opsiyonel ama guclu sinyal)
- `install_path` (opsiyonel)

### 6.1 Girdi Alanlarinin Kullanimi

`app_name`
- Temel eslesme girdisidir
- Klasor, dosya, task, service, registry anahtari ve uninstall kayitlari ile eslestirmede kullanilir

`publisher`
- Vendor adina gore false positive azaltmak icin kullanilir
- Ozellikle `ProgramData`, registry ve baslangic girislerinde faydalidir

`exe_name`
- Shortcut, process izi, startup kayitlari, App Paths ve bazi registry alanlarinda yardimci olur

`install_path`
- Tespit edilen kurulum koklerini dogrulamak icin kullanilir
- Bu path ve alt dizinleri leftover kapsamindan haric tutmak icin kullanilir
- Uninstall registry verisi eksik veya bozuk ise fallback sinyal olarak kullanilir

### 6.2 Install Path Kullanimi Hakkinda Karar

Kullanicidan `install_path` istemek mantiksiz degildir. Ancak bu bilgi birincil kaynak olmamalidir.

Onerilen akis:

1. Arac once sistemden muhtemel kurulum koklerini otomatik tespit eder
2. Bu kokler kullaniciya gosterilir
3. Kullanici isterse `install_path` ile duzeltme veya ekleme yapar
4. Tarama motoru bu path'leri leftover haric tutar

Bu yaklasim:

- Kullaniciya gereksiz yuk bindirmez
- Eksik registry kayitlarinda manuel destek saglar
- Kurulum klasorunun leftover sayilmasini onler

## 7. Kontrol Edilecek Alanlar

Bu baslik, projenin cekirdek tarama kapsamidir.

### 7.1 Varsayilan Olarak Taranacak Dosya Sistemi Alanlari

- `%AppData%` -> `C:\Users\<user>\AppData\Roaming`
- `%LocalAppData%` -> `C:\Users\<user>\AppData\Local`
- `%LocalAppData%\LocalLow`
- `%LocalAppData%\Temp`
- `%LocalAppData%\VirtualStore`
- `%ProgramData%`
- `%Temp%`
- `C:\Windows\Temp`
- `%AppData%\Microsoft\Windows\Start Menu\Programs`
- `%ProgramData%\Microsoft\Windows\Start Menu\Programs`
- `%UserProfile%\Desktop`
- `%Public%\Desktop`
- `C:\Windows\System32\Tasks`

### 7.2 Duruma Gore Taranabilecek Ek Alanlar

- `C:\Windows\ServiceProfiles\LocalService\AppData\Local`
- `C:\Windows\ServiceProfiles\LocalService\AppData\Roaming`
- `C:\Windows\ServiceProfiles\NetworkService\AppData\Local`
- `C:\Windows\ServiceProfiles\NetworkService\AppData\Roaming`
- `%LocalAppData%\Packages`
- `%LocalAppData%\CrashDumps`

Not:

- `Packages` klasoru MSIX / Store uygulamalari icin degerlidir
- `Packages` icin temel klasor seviyesi tarama MVP'de opsiyonel veya "extended scan" profiline alinabilir; MSIX / Store uygulamalari icin daha derin destek ikinci asamaya birakilmalidir

### 7.3 Opsiyonel ve Riskli Kullanici Veri Alanlari

Bu alanlar varsayilan olarak kapali olmalidir. Tarama oncesi kullaniciya false positive riski gosterilmelidir.

- `%UserProfile%\Documents`
- `%UserProfile%\Saved Games`
- `%UserProfile%\Pictures`
- `%UserProfile%\Downloads`
- OneDrive altindaki esdeger klasorler

Beklenen uyari metni mantigi:

- Bu alanlarda uygulama ile ilgisiz kullanici dosyalari bulunabilir
- Eslesme kurallari isim benzerligine dayanirsa yanlis tespit riski artar
- Sonuclar otomatik silme icin degil, manuel inceleme icin sunulur

### 7.4 Registry Alanlari

Temel registry tarama alanlari:

- `HKCU\Software`
- `HKLM\Software`
- `HKLM\Software\WOW6432Node`
- `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall`
- `HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall`
- `HKLM\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall`

Ek registry alanlari:

- `HKCU\Software\Classes`
- `HKLM\Software\Classes`
- `HKCR`
- `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
- `HKLM\Software\Microsoft\Windows\CurrentVersion\Run`
- `RunOnce`
- `StartupApproved`
- `App Paths`
- `HKLM\SYSTEM\CurrentControlSet\Services`

### 7.5 Dikkatli Degerlendirilecek Artefact Alanlari

Bu alanlar ilk surumde tarama disi tutulabilir veya ayri profile alinabilir:

- Prefetch
- RecentDocs
- UserAssist
- ShimCache
- Amcache
- Windows Installer cache
- DriverStore

Gerekce:

- Bunlar gercek leftoverdan cok sistem artefact'i veya forensic iz niteliginde olabilir
- Yanlis pozitif ve dusuk fayda riski yuksektir

## 8. Kurulum Dizini Haric Tutma Kurallari

Kurulum dizini leftover olarak isaretlenmemelidir.

### 8.1 Kurulum Koku Tespit Kaynaklari

Kurulum koku tespiti asagidaki kaynaklardan yapilmalidir:

- Uninstall registry kayitlari icindeki `InstallLocation`
- `UninstallString`
- `DisplayIcon`
- `App Paths`
- Start Menu shortcut hedefleri
- Kullanici tarafindan girilen `install_path`

### 8.2 Haric Tutma Kurallari

- Tespit edilen kurulum root path ve alt dizinleri leftover sayilmaz
- Path karsilastirmasi normalize edilmis canonical path uzerinden yapilir
- Buyuk/kucuk harf farki goz ardi edilir
- Mumkunse symlink, junction ve short path farklari normalize edilir
- `Program Files` veya `Program Files (x86)` geneli haric tutulmaz; sadece urune ait kok path haric tutulur
- Shared alanlar otomatik olarak leftover sayilmaz

### 8.3 Yanlis Haric Tutmayi Onleme

Su alanlar "install root" kabul edilmemelidir:

- `C:\Program Files`
- `C:\Program Files (x86)`
- `C:\ProgramData`
- `C:\Windows`
- `C:\Users\<user>\AppData`

Ancak bu dizinlerin altinda urune ozel daha dar bir kok tespit edilmisse o yol haric tutulabilir.

## 9. Eslesme ve Confidence Mantigi

Bulgu kalitesi icin sadece isim gecmesi yeterli olmamalidir. Her bulgu bir confidence seviyesi ile etiketlenmelidir.

### 9.1 Ornek Sinyaller

Guclu sinyaller:

- Klasor veya registry key adinin `app_name` ile birebir veya cok yakin eslesmesi
- `publisher` ile ayni vendor alaninda bulunmasi
- `exe_name` veya urune ait bilinen binary adinin gecmesi
- Uninstall kayitlariyla bag kurulabilmesi

Orta seviye sinyaller:

- `app_name` parcali eslesmesi
- `publisher` veya urun adi ile birden fazla zayif sinyalin birlesmesi
- Startup/task/service girdilerinin urune ait path veya command icermesi

Zayif sinyaller:

- Sadece genel bir kelime eslesmesi
- Paylasimli veya kalabalik klasorlerde tek basina isim benzerligi

### 9.2 Ornek Confidence Seviyeleri

`high`
- Birden fazla guclu sinyal var
- Uygulamaya baglilik yuksek

`medium`
- En az bir anlamli sinyal var ama shared olma ihtimali mevcut

`low`
- Zayif ad benzerligi var
- Kullanici incelemesi olmadan guvenilmemeli

## 10. Onerilen Mimari

Ilk surum icin onerilen paket yapisi:

```text
leftover_cleanup/
  src/
    leftover_cleanup/
      cli.py
      config.py
      models/
        app_identity.py
        finding.py
        scan_request.py
        scan_result.py
      discovery/
        install_root_detector.py
        uninstall_registry_reader.py
        shortcut_inspector.py
      scanners/
        filesystem_scanner.py
        registry_scanner.py
        task_scanner.py
        service_scanner.py
      matchers/
        text_matcher.py
        path_matcher.py
        registry_matcher.py
      scoring/
        confidence.py
      reporting/
        terminal_reporter.py
        json_reporter.py
      utils/
        path_utils.py
        registry_utils.py
        windows_env.py
  tests/
    ...
```

### 10.1 Modul Sorumluluklari

`cli.py`
- Kullanici girdilerini alir
- Scan profili ve opsiyonel alan secimlerini yonetir

`models/`
- Veri yapilarini merkezi sekilde tanimlar

`discovery/`
- Uygulama kimligi ve kurulum kokleri icin sistemden sinyal toplar

`scanners/`
- Belirli kaynagi tarar ve ham bulgu uretir

`matchers/`
- Isim, path, vendor ve registry eslesme mantigini tek yerde toplar

`scoring/`
- Confidence hesaplamasini merkezi sekilde yapar

`reporting/`
- Sonuclari kullanici dostu bicimde sunar

`utils/`
- Windows ortam degiskenleri, path normalize etme ve registry yardimcilari gibi tekrar kullanilan islevleri tutar

## 11. Tarama Akisi

Onerilen yuksek seviye akis:

1. Kullanici girdileri toplanir
2. Sistemden uninstall ve path sinyalleri okunur
3. Muhtemel install root listesi cikarilir
4. Kullanici verdiyse `install_path` bu listeye eklenir veya duzeltir
5. Exclusion listesi normalize edilir
6. Varsayilan tarama alanlari gezilir
7. Opsiyonel riskli alanlar secim varsa taranir
8. Registry/task/service taramalari yapilir
9. Ham bulgular eslestirilir ve skorlanir
10. Sonuclar confidence seviyesine gore gruplanir
11. Rapor terminalde ve gerekirse JSON formatinda sunulur

## 12. Teknik Kurallar

- Kod Python paket yapisinda gelistirilmelidir
- Tek dosyali script mimarisi olusturulmamalidir
- Scanner modulleri arasi bagimlilik minimum tutulmalidir
- Platform mantigi acikca Windows odakli yazilmalidir
- Read-only davranis varsayilan olmalidir
- Hata durumlarinda tarama tamamen durmek yerine kaynaga ozgu hata raporlanmalidir
- Admin yetkisi gerektiren alanlar icin uygun uyari verilmelidir

## 13. Test Stratejisi

Ilk asamada asagidaki testler planlanmalidir:

- Path normalization testleri
- Install root exclusion testleri
- Text matching ve confidence scoring testleri
- Registry parser unit testleri
- Scanner bazli smoke testler
- False positive odakli fixture testleri

Ozellikle test edilmesi gereken senaryolar:

- Kurulum klasoru leftover sayilmamali
- `Documents` taramasi kapaliyken kullanici verisi alanlari taranmamali
- Genel isimli uygulamalarda dusuk confidence uretilmeli
- `publisher` bilgisi varken daha iyi filtreleme yapilmali

## 14. MVP Icin Uygulama Sirasi

1. Proje iskeleti ve paket yapisi
2. Veri modelleri ve config katmani
3. Install root discovery mantigi
4. Dosya sistemi scanner
5. Registry scanner
6. Confidence scoring ve eslesme mantigi
7. Terminal raporlama
8. Opsiyonel alanlar icin CLI sorulari
9. Testler

## 15. Acik Kararlar ve Notlar

- `publisher` alaninin ne kadar zorunlu oldugu UX tarafinda netlestirilmeli -> opsiyonel, ayrica publisheri nasil ogrenecegini kullaniciya anlatabiliriz (kisa bir sekilde)
- Tum kullanici profilleri taranacaksa admin gereksinimi ayrica ele alinmali
- `Packages` taramasi icin yon netlestirilmeli -> temel klasor seviyesi tarama MVP'de opsiyonel olabilir; MSIX / Store uygulamalari icin daha derin destek ikinci asamaya birakilmalidir
- `installer file name` ilk surum icin birincil girdi olmak zorunda degil; faydasi sinirli, ama ileride yardimci metadata olarak eklenebilir
- Otomatik silme ozelligi gelirse ayri bir review/approval akisi ile gelmelidir -> MVP kesinlikle read only, yoldan kesinlikle sapilmasin, silme islemleri kesinlikle bu asamada olmayacak.

## 16. Sonuc

Bu proje icin dogru ilk adim, genis ama kontrolsuz bir tarama degil; dusuk false positive ile calisan, moduler ve guvenli bir leftover tespit motoru kurmaktir.

MVP icin en uygun yon:

- Read-only calisan bir CLI
- Install root haric tutma mantigi
- Varsayilan guvenli tarama alanlari
- Opsiyonel riskli kullanici veri alanlari
- Confidence bazli raporlama

Bu dokuman, kodlama asamasinda uygulanacak temel referans olarak kullanilmalidir.
