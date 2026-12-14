# AGENTS.md

## المشروع
arsub: أداة CLI بلغة Python لدمج فيديو/صوت وإضافة ترجمة عربية RTL عبر FFmpeg. الترخيص: MIT.

## الأوامر
- تثبيت: `pip install -e ".[dev]"`
- اختبار: `pytest -q`
- lint: `ruff check . && ruff format --check .`
- أنواع: `mypy src`

## قواعد
- Python 3.10+، type hints إجبارية، docstrings قصيرة.
- كل ميزة لها اختبار؛ لا تدمج PR والاختبارات فاشلة.
- لا تُضف مكتبة جديدة بدون سبب مكتوب في وصف الـ PR.
- FFmpeg عبر `subprocess.run([...])` بقائمة وسائط، ولا تستخدم `shell=True` أبدًا.
- أي مسار ملف يمر عبر `pathlib.Path` وتُتحقق صلاحيته قبل التنفيذ.
- النصوص العربية: اختبر دائمًا مع تشكيل وأرقام وكلمات إنجليزية مختلطة.
- Commits بنمط Conventional Commits.
- PR صغير لكل مرحلة، ووصفه يشرح ماذا تغيّر وكيف اختُبر.
- لا أسرار ولا مفاتيح في الكود.
- استخدم المهارات في `.github/skills/` عند انطباق وصفها.

## هيكل المشروع
```
src/arsub/      الكود (cli.py, ffmpeg.py, subtitles.py, presets.py)
tests/          الاختبارات
docs/           التوثيق
```
