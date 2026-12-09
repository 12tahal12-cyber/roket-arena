ROKET ARENA V0.4 — MULTIPLAYER

Render kurulumu:
1. Bu ZIP'i aç; içindeki dosyaları GitHub deposunun köküne yükle.
2. Render'da New > Web Service ile depoyu seç. Runtime Python.
   Build Command: pip install -r requirements.txt
   Start Command: python server.py
3. Yayın tamamlanınca Render'ın verdiği HTTPS adresini aç. Sunucu adresi otomatik dolar.
4. Online > mod ve stadyum > oda oluştur. Arkadaşların aynı bağlantıyı açıp aynı oda koduyla katılır. Host maçı başlatır. En az 2, en çok 6 oyuncu.

Yerel deneme: pip install -r requirements.txt ; python server.py ; http://localhost:8000
Aynı Wi-Fi'deki cihazlar sunucuyu çalıştıran bilgisayarın yerel IP adresini kullanabilir (güvenlik duvarı izin verirse).
Sunucu henüz internette yayınlanmış değildir. Ücretsiz barındırmada uyku ve gecikme olabilir. Bu sürüm host-temelli, hileye dayanıklı olmayan bir prototiptir; host ayrılırsa oda kapanır. Oyuncu parası ve garajı cihazda tutulur. Kod alanı gizlidir ancak HTML'deki yerel doğrulama güvenli bir sunucu sırrı değildir.
