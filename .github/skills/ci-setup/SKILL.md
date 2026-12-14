---
name: ci-setup
description: إعداد GitHub Actions لاختبار وlint المشروع على عدة إصدارات بايثون وأنظمة، ولنشر الإصدارات على PyPI. استخدمها عند إضافة أو إصلاح CI.
---

# ci-setup

1. أنشئ `.github/workflows/ci.yml`: يعمل على push وpull_request، matrix لبايثون 3.10 و3.11 و3.12 على ubuntu وmacos.
2. الخطوات: checkout، setup-python، تثبيت FFmpeg (`apt-get install -y ffmpeg` أو `brew install ffmpeg`)، `pip install -e ".[dev]"`، ثم ruff وmypy وpytest.
3. اضبط `permissions: contents: read` كحد أدنى.
4. ثبّت إصدارات الـ actions (مثلاً `actions/checkout@v4`).
5. أنشئ `.github/workflows/release.yml` يعمل عند وسم `v*` وينشر على PyPI عبر Trusted Publishing (OIDC) بدون تخزين توكن.
6. أضف `.github/dependabot.yml` لتحديث pip وgithub-actions أسبوعيًا.
7. أضف شارة حالة CI في README.
