# Yerel Kütüphane Sistemi (Django)

Modern, Bootstrap 5 tabanlı, 4 ana sayfalı bir kütüphane yönetim sistemi. Hem local (geliştirme) hem de production (web sunucusu) ortamında çalışacak şekilde tasarlanmıştır.

## Özellikler
- Hoş geldiniz sayfası (ilk ziyaret)
- Dinamik navbar (giriş durumuna ve role göre)
- Kitap ödünç verme/iade (mevcut veya yeni üye ile)
- Kitap ekleme (form doğrulama, başlık/yazar normalizasyonu)
- Kitapları listeleme (filtre, arama, sayfalama)
- Üye listesi (admin)
- Admin giriş/çıkış
- Başarılı/hatalı işlemler için mesajlar
- JSON API uçları
- Bootstrap 5 ile responsive arayüz
- `django-widget-tweaks` ile formlarda Bootstrap desteği
- Yönetim komutu ile örnek veri yükleme
- Unit testler

---

## Kurulum (Sunucuyu Başlatmadan Önce Mutlaka Yapılması Gerekenler, Eksiksiz Hepsi Yapılmalı) 

### 1) Bağımlılıklar
Terminalde:
```
pip install -r requirements.txt
```

### 2) SECRET_KEY OLUŞTURMA / DEĞİŞTİRME
Django projesinin güvenliği için kendi benzersiz SECRET_KEY'inizi oluşturmalısınız. Varsayılan anahtarı asla production'da kullanmayın!

Yeni SECRET_KEY oluşturmak için:
Terminalde:
```
python manage.py shell
```
Python shell'de:
```
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```
Çıkan anahtarı `Library/Library/settings.py` dosyasındaki `SECRET_KEY = ...` satırına yapıştırın.


### 3) Admin Kullanıcısı Oluşturma 
Terminalde:
```
python manage.py createsuperuser
```
> **UYARI:** Yönetici girişi ve admin işlemleri için bu adım zorunludur.


### 4) Sunucuyu Başlatma
Terminalde:
```
python manage.py runserver
```

Projeye giriş: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---------------------------------



## Değiştirilebilir Kimlik Alanı Hakkında Not

Projede üyeler varsayılan olarak `member_id` ile eşleştirilir. Farklı kurumlarda okul numarası (`ogrenci_no`), TC kimlik numarası (`tc_no`) gibi başka bir alan kullanmak isterseniz, aşağıdaki adımları uygulayarak kolayca değiştirebilirsiniz:

- `Member` modelinde `member_id` alanının adını ve ilgili yerleri yeni alan adıyla değiştirin.
- Formlarda, view'larda ve template/API'de bu alanı güncelleyin.

Örnek (modelde):
```python
class Member(models.Model):
    ogrenci_no = models.CharField(max_length=64, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
```

Örnek (formlarda):
```python
# MemberForm
class MemberForm(forms.ModelForm):
    new_ogrenci_no = forms.CharField(max_length=64, label="Öğrenci No")
    class Meta:
        model = Member
        fields = ["first_name", "last_name"]
    def clean_new_ogrenci_no(self):
        val = self.cleaned_data["new_ogrenci_no"].strip()
        if Member.objects.filter(ogrenci_no=val).exists():
            raise ValidationError("Bu öğrenci numarası zaten kullanımda.")
        return val
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.ogrenci_no = self.cleaned_data["new_ogrenci_no"]
        if commit:
            instance.save()
        return instance

# ExistingMemberForm
class ExistingMemberForm(forms.Form):
    existing_ogrenci_no = forms.CharField(max_length=64, label="Öğrenci No")
    def clean_existing_ogrenci_no(self):
        value = self.cleaned_data["existing_ogrenci_no"]
        if not Member.objects.filter(ogrenci_no=value).exists():
            raise ValidationError("Bu öğrenci numarası ile üye bulunamadı.")
        return value
```

Alan adını değiştirdikten sonra, kodun her yerinde aynı ismi kullandığınızdan emin olun.

---


## Production (Canlı Sunucu) Ayarları

### Önemli Ayarlar ve Amaçları
- DEBUG Geliştirme ortamında `True`, production'da `False` olmalı. Production'da hata detayları gizlenir ve güvenlik ayarları devreye girer.
- SECRET_KEY Uygulamanın güvenliği için zorunlu, rastgele ve gizli bir anahtar. Production'da mutlaka değiştirilmeli ve kimseyle paylaşılmamalı.
- ALLOWED_HOSTS: Uygulamanın çalışmasına izin verilen domain veya IP adresleri. Production'da sadece kendi domain(ler)inizi yazın.
- SECURE_SSL_REDIRECT: Production'da HTTPS zorunlu kılar (DEBUG=False iken aktif edilir).
- SESSION_COOKIE_SECURE & CSRF_COOKIE_SECURE**: Cookie'lerin sadece HTTPS üzerinden iletilmesini sağlar (DEBUG=False iken aktif edilir).

### Production için settings.py Örneği
```
DEBUG = False
SECRET_KEY = 'buraya-kendi-anahtarınızı-girin'
ALLOWED_HOSTS = ['siteniz.com', 'www.siteniz.com']
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

## Testler
Terminalde:
```
cd Library
python manage.py test
```

## Lisans
Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.
