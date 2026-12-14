---
name: oss-bootstrap
description: تجهيز مشروع مفتوح المصدر جديد بالملفات القياسية (README, LICENSE, CONTRIBUTING, قوالب Issues وPR). استخدمها عند بدء ريبو أو عند نقص هذه الملفات.
---

# oss-bootstrap

1. أنشئ `pyproject.toml` (hatchling أو setuptools) مع اسم المشروع arsub والإصدار 0.1.0 ونقطة دخول `arsub = arsub.cli:main`.
2. أنشئ `README.md` بالإنجليزية و`README.ar.md` بالعربية، ويحتويان: نبذة، سبب وجود الأداة، التثبيت، أمثلة استخدام، مكان GIF قبل/بعد، المساهمة، الترخيص.
3. أضف `LICENSE` (MIT) باسم صاحب الريبو والسنة الحالية.
4. أضف `CONTRIBUTING.md` (إعداد البيئة، الاختبارات، أسلوب الـ commits، خطوات فتح PR).
5. أضف `CODE_OF_CONDUCT.md` (Contributor Covenant) و`SECURITY.md` (طريقة الإبلاغ عن ثغرة).
6. أضف `.github/ISSUE_TEMPLATE/bug_report.md` و`feature_request.md` و`.github/PULL_REQUEST_TEMPLATE.md` (ما الذي تغيّر؟ كيف اختُبر؟ قائمة تحقق).
7. أضف `.gitignore` لبايثون.
8. لا تنتقل لكتابة الميزات قبل اكتمال ما سبق.
