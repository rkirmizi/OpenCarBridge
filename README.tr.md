# OpenCarBridge

[English](README.md) | [Türkçe](README.tr.md)

**Macera doğamızda var. Teknoloji avantajımız.**

**Go Wild. Stay Connected.**

![GO WILD hedeflenen araç görünümü](docs/assets/pajero-iv/Red%20Go%20Wild%20Mountain%20Expedition-1.png)

*GO WILD — hedeflenen dış görünüm; yapay zekâ ile oluşturulmuş konsept, doğrulanmış modifikasyon değildir.*

![OpenCarBridge ürün konsepti](docs/assets/opencarbridge-concept.png)

*Konsept görseli: donanım, boyutlar ve özellikler öneri niteliğindedir, doğrulanmamıştır.*

Mevcut araçlar için açık kaynaklı, modüler, bağlantılı konfor sistemi.

**Durum:** pre-alpha; doğrulanmış araç uyumluluğu yoktur.

> OpenCarBridge araç kontrol sertifikası veya araç modifikasyonu talimatı değildir.
> İlk sürümler sentetik ve salt okunurdur. Tezgâh ve güvenlik kabul kriterleri
> bağımsız olarak tamamlanmadan bu projeyi bir araca bağlamayın.
> Ayrıntılar: [Proje durumu](docs/PROJECT_STATUS.md).

## Buradan başlayın

| Amaç | Kaynak |
|---|---|
| Yerel kurulum | [Kurulum kılavuzu](INSTALL.md) |
| API kullanımı | [Backend kılavuzu](backend/README.md) |
| Mobil dashboard derleme | [Mobil kılavuzu](mobile/README.md) |
| Firmware çalıştırma | [Firmware kılavuzu](firmware/README.md) |
| Şema kataloğu | [Sözleşmeler](contracts/README.md) |
| Araç kapsamı | [Desteklenen araçlar](docs/vehicles.md) |
| Hazırlık durumunu takip etme | [Proje durumu](docs/PROJECT_STATUS.md) |
| Tüm dokümantasyon | [Dokümantasyon dizini](docs/README.md) |

## İlk referans aracımız: 2015 Mitsubishi Pajero IV

Beyaz 3.2 DI-D — planlanan referans araç, henüz doğrulanmadı.

```mermaid
flowchart LR
 P[2015 Pajero IV] --- B[OpenCarBridge kontrol kutusu]
 B --- C[Konfor modülleri]
 B --- D[İsteğe bağlı bağlantı ve kameralar]
```

[Pajero konseptini](docs/vehicles/pajero-iv.md) veya [Desteklenen Araçlar](docs/vehicles.md) kataloğunu inceleyin.

## Aracınızı keşfedin

- [2015 Mitsubishi Pajero IV konsepti](docs/vehicles/pajero-iv.md)
- [2010 Kia Sorento XM konsepti](docs/vehicles/sorento-xm.md)

Her ikisi de planlanmıştır, doğrulanmamıştır.

## Çevrimdışı öncelikli, üç katmanlı mimari (öneri)

OpenCarBridge, bağımsız dağıtılabilen üç bileşenli bir monorepodur.

```mermaid
flowchart LR
 M[Mobil: iOS ve Android] <-->|HTTPS - uzaktan| B[Backend API]
 M <-->|Kimliği doğrulanmış BLE - yerel| V[Araç kontrolcüsü]
 B <-->|Kimliği doğrulanmış şifreli kanal| V
 V --- C[Korumalı araç arayüzleri]
```

- `vehicle/`: düşük güçlü MCU yazılımı, donanım arayüzleri, araç adaptörleri ve isteğe bağlı ağ geçidi.
- `backend/`: Python API, cihaz kimliği, telemetri, uyarılar ve komut yaşam döngüsü.
- `mobile/`: sentetik ve salt okunur gösterge paneli taslağı içeren ortak Flutter iOS/Android uygulaması.
- `contracts/`: bileşenler arasında paylaşılan sürümlü telemetri ve komut şemaları.
- `infra/`: tekrarlanabilir geliştirme ve dağıtım altyapısı.

Mevcut Python simülatörü, taşıma ve CI birlikte güncellenene kadar mevcut konumunda kalır. TLS üzerinden MQTT aday protokoldür, kesinleşmemiştir.

## Üç çalışma modu

| Mod | Bağlantı | Amaç |
|---|---|---|
| Yerel | Kimliği doğrulanmış Bluetooth Low Energy | İnternet veya backend olmadan telemetri okuma, tercihleri ayarlama ve ayrı ayrı doğrulanmış konfor işlevlerini isteme |
| Uzaktan | İnternet ve backend | Kimliği doğrulanmış uzaktan telemetri ve desteklenen komutlar |
| Otonom | Cihaz üzerindeki politika ve kalıcı yapılandırma | Telefon veya sunucu olmadan seçili, doğrulanmış davranışlar |

Yerel çalışma isteğe bağlı bir bulut özelliği değil, temel gereksinimdir. Mobil uygulama mevcutsa kimliği doğrulanmış yerel oturumu tercih eder ve bağlantı durumunu açıkça gösterir. Uzaktan bağlantıya geçiş komutları sessizce tekrarlamamalıdır. Her iki taşıma yöntemi sürümlü anlamsal komutları ve aynı araç tarafı yetkilendirme ve güvenlik politikasını kullanır; ham CAN erişimi açılmaz.

Kontrolcü, desteklenen cam, ayna, kilit ve sunroof tercihleri dahil sürümlü ayarları korumalı kalıcı bellekte tutar. Eşleştirme açık araç sahibi yetkilendirmesi, şifreli ve kimliği doğrulanmış oturumlar, tekrar saldırısı koruması ve yerel iptal/sıfırlama yolu gerektirir. BLE sinyal gücü veya bağlantının kopması tek başına kilitleme ya da kapatma başlatmamalıdır. Yolcu ve anahtar güvenliği, OEM sıkışma koruması, araç durumu ve işlev bazlı doğrulama önkoşuldur. Desteklenmeyen veya belirsiz işlevler devre dışı kalır. Çevrimdışı çalışma OEM kontrollerini korumalı ve güvenli biçimde hata vermelidir.

## Mimari (öneri)

```mermaid
flowchart TD
 UI[Mobil yerel arayüz] <-->|BLE| MCU[Düşük güçlü MCU: ESP32 adayı]
 Host[İsteğe bağlı Python Linux ağ geçidi] --> MCU
 MCU --- Config[Kalıcı ayarlar ve güvenlik politikası]
 MCU --> CAN[Korumalı CAN arayüzü]
 CAN --> Vehicle[Araç: başlangıçta yalnızca dinleme]
 Host --> Plugins[Araç adaptörleri ve özellik eklentileri]
 Host --> LTE[İsteğe bağlı LTE ve GNSS]
```

MCU watchdog, uyku ve hata halinde sessiz kalma davranışını yönetir. Python isteğe bağlı hizmetleri barındırır. ESP-IDF adaydır; donanım seçiminden önce alternatifler karşılaştırılmalı ve güç tüketimi ölçülmelidir. Docker MCU çalışma ortamı değil, geliştirme ve tekrarlanabilir derlemeler içindir.

## Yol haritası

| Hedef | Tamamlanma ölçütleri |
|---|---|
| POC v0.1 | Simülatör, BLE prototipi, pasif tezgâh CAN kaydı, güç ve hata testleri |
| MVP v0.2 | Pajero IV salt okunur telemetri, çevrimdışı BLE arayüzü, güvenli kalıcı ayarlar, uyku/uyanma doğrulaması |
| v0.3 Konfor | Ayrı ayrı doğrulanmış cam, ayna ve klima modülleri |
| v0.4 Bağlantı | Kimliği doğrulanmış LTE/GNSS, zamanlama ve imzalı güncellemeler |
| v0.5 Genişleme | Sorento XM adaptörü, ekran, kamera ve aksesuar modülleri |

## Teknik dokümantasyon

[Donanım, güç bütçesi, bağlantılar ve Pajero montaj kılavuzu](docs/technical/README.md).

## Geliştirme

Docker ve Docker Compose v2 gereklidir; ana makinede Python kurulumu gerekmez. Depo kökünde çalıştırın:

```sh
docker compose build
docker compose run --rm dev ruff check .
docker compose run --rm dev mypy src tests
docker compose run --rm dev
```

Test konteyneri ağ erişimi olmadan çalışır. CI aynı komutları kullanır; mevcut test komutu %100 toplam dal dahil kapsam gerektirir. Firmware araç zinciri ve donanım testleri henüz planlanmaktadır. Kapsam tek başına güvenliği kanıtlamaz. develop ve main için önerilen koruma: PR, en az bir onay, başarılı `quality` kontrolü ve doğrudan push engeli. Bu ayarların etkinliği ayrıca doğrulanmalıdır.

## Katkı süreci

Kabul ölçütleriyle atomik işler açın. develop dalından başlayın, Conventional Commits kullanın, develop hedefli PR açın ve inceleme ile başarılı CI gerektirin. Sürümler develop-to-main PR ve sürüm etiketleriyle yayımlanır. Kalıcı dallara doğrudan commit yapılmaz.

## Güvenlik

Önce tezgâh testleri; araçta herhangi bir kontrol öncesi pasif gözlem. OEM işleyişini koruyun, hata halinde sessiz kalın, otomotiv gerilim geçişlerine karşı koruyun ve uzaktan ham CAN erişimi açmayın. Uzaktan çalıştırma bağımsız güvenlik ve hukuki incelemeye kadar araştırma konusudur. Immobilizer atlatma veya güvenlik kritik kontrol yoktur. Kamu yollarında kullanım için doğrulanmamıştır.

## Lisans

[GNU GPL v3](LICENSE).

## Desteklenen araçlar

İlk hedefler: 2015 Mitsubishi Pajero IV 3.2 DI-D ve Kia Sorento XM (varyant bekliyor). Her ikisi de planlanmıştır, doğrulanmamıştır. [Uyumluluk kataloğu](docs/vehicles.md) veya [araç desteği talebi](https://github.com/rkirmizi/OpenCarBridge/issues/new?template=vehicle-support.yml).

Kurulum: [INSTALL.md](INSTALL.md).
