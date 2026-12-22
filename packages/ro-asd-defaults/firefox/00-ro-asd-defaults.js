// Ro-ASD: Firefox varsayılanları. Kullanıcı Ayarlar'dan ya da about:config'ten değiştirebilir.
// Fedora'nın firefox-redhat-default-prefs.js dosyasındaki Fedora sayfalarının yerini alır:
// Firefox bu dizini ters alfabetik okur, son okunan kazanır; "00-" öneki bu yüzden gerekli.

// Ana sayfa ve yeni sekme Firefox'un kendi sayfası; sabitlenmiş Fedora kutusu yok.
pref("browser.startup.homepage", "about:home");
pref("browser.newtabpage.pinned", "[]");

// Dil sistemden alınır; paketi distribution/extensions/locale-<dil> sağlar.
pref("intl.locale.requested", "");

// Yeni profilin ilk yer imleri. Fedora'nınkiler Firefox'un içine derlenmiştir;
// bu dosya varsa Firefox yeni profilde onların yerine bunu içe aktarır.
pref("browser.bookmarks.file", "/usr/share/ro-asd/firefox/bookmarks.html");
