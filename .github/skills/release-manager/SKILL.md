---
name: release-manager
description: إدارة الإصدارات بنمط semver وتجهيز CHANGELOG وGitHub Release والنشر على PyPI. استخدمها عند طلب إصدار جديد.
---

# release-manager

1. حدد نوع الإصدار من تغييرات `Unreleased`: patch للإصلاحات، minor للميزات، major للتغييرات الكاسرة.
2. حدّث الإصدار في `pyproject.toml` ونقل بنود `Unreleased` إلى قسم الإصدار الجديد بتاريخه.
3. تأكد أن CI أخضر على الفرع الرئيسي.
4. افتح PR باسم `chore(release): vX.Y.Z` ولا تنشئ الوسم قبل دمجه.
5. بعد الدمج يُنشأ الوسم `vX.Y.Z` وتُكتب ملاحظات الإصدار من CHANGELOG.
6. لا تنشر على PyPI يدويًا؛ الـ workflow هو المسؤول.
