# arsub

[![CI](https://github.com/alkaderpro/arsub/actions/workflows/ci.yml/badge.svg)](https://github.com/alkaderpro/arsub/actions/workflows/ci.yml)

`arsub` أداة سطر أوامر لـ Python 3.10 أو أحدث لصنّاع المحتوى، تحرق الترجمة العربية
باتجاه RTL وربط صحيح للحروف في الفيديو. تحوّل SRT إلى ASS وتستخدم FFmpeg وlibass،
مع الحفاظ على التشكيل والنصوص المختلطة من العربية والإنجليزية والأرقام.

![ترجمة عربية RTL محروقة في فيديو باستخدام arsub](docs/assets/arsub-demo.png)

## التثبيت

```bash
pip install -e ".[dev]"
```

ثبّت FFmpeg المبني مع libass وHarfBuzz:

- Ubuntu: `sudo apt-get install -y ffmpeg`
- macOS: `brew install ffmpeg`

## حرق الترجمة

```bash
arsub burn video.mp4 subs.srt -o out.mp4
```

اختر الخط والحجم والموضع العمودي:

```bash
arsub burn video.mp4 subs.srt -o out.mp4 \
  --font "Noto Naskh Arabic" --font-size 52 --position bottom
```

صدّر أول خمس ثوانٍ فقط لمعاينة شكل الترجمة:

```bash
arsub burn video.mp4 subs.srt -o preview.mp4 --preview
```

للملفات ذات ترميز عربي قديم، مرّر `--encoding windows-1256`.
يقبل `--position` القيم `top` أو `center` أو `bottom`، ويتراوح حجم الخط من 12 إلى
200. يكون الفيديو الناتج بترميز H.264 مع نسخ مسار الصوت الأصلي.

## استكشاف الأخطاء

- **FFmpeg غير موجود:** ثبّت FFmpeg وتأكد من توفر الأمر `ffmpeg` في `PATH`.
- **libass أو HarfBuzz غير متاح:** استخدم نسخة FFmpeg تحتوي فلتر `ass` وlibass و
  HarfBuzz. تجري الأداة فحصًا قصيرًا للدعم قبل التحويل.
- **الخط غير موجود:** ثبّت Cairo أو Noto Naskh Arabic واختره باستخدام `--font`؛
  تظهر رسالة تحذير عند توفر fontconfig.
- **خطأ في فك الترميز:** مرّر الترميز الصحيح باستخدام `--encoding`.
- **لا يوجد ناتج أو التوقيت غير صالح:** تحقق من صحة الطوابع الزمنية ووجود نص في SRT.

## أمثلة ومعاينة

راجع [docs/examples.md](docs/examples.md) لأمثلة كاملة. يمكن وضع GIF اختياري للمقارنة
قبل وبعد في `docs/assets/arsub-before-after.gif`.

## المساهمة

راجع [CONTRIBUTING.md](CONTRIBUTING.md) لإعداد بيئة التطوير والاختبارات.
الترخيص MIT؛ راجع [LICENSE](LICENSE).
