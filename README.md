# SRJ Motion Director

**حوّل شعارك إلى فيديو بخمس ثوانٍ من الحركة والصوت.**  
A local logo animator and an AI agent skill by [SRJ](https://www.instagram.com/srj9pro/).

![Spin demo with an orbiting orange dot and a blue camera push](spin.gif)

## جرّبها على شعارك

[حمّل المهارة مع السكربت](https://github.com/8q37/srj-motion-director/raw/refs/heads/main/srj-motion-director.zip) وفك الضغط. إذا تستخدم وكيل برمجة يدعم ملفات `SKILL.md`، ضيف مجلد `srj-motion-director` لمجلد مهاراته. في Codex تگدر تخلي المجلد داخل `.agents/skills/` بمشروعك. افتح جلسة جديدة وأرفق شعارك وجرّب هذا الطلب.

> استخدم $srj-motion-director وحرّك شعاري بفيديو ريلز. أريد حركة دوران، خلفية زرقاء ومؤثرات متزامنة. صدّر الفيديو بصيغة MP4.

إذا شعارك بيه كتابة جرّب `glide` حتى تبقى واضحة. استخدم شعار PNG فاتح بخلفية شفافة. الأداة تشتغل محلياً وتحتاج بايثون والمكتبات أدناه وFFmpeg. إذا تحب تشغّلها بنفسك، نفّذ الأوامر من المجلد اللي بيه ملف README بعد تنزيل المشروع كامل ووضع شعارك باسم `logo.png`.

## Run locally

Python 3.10+, Pillow, NumPy and FFmpeg with libx264 and AAC on PATH. Use a fresh virtual environment. No API key or cloud rendering. The renderer creates a five-second video at 30 fps. Rendering time depends on hardware. Sound effects are synthesized locally.

```sh
python -m pip install -r requirements.txt
python scripts/render.py logo.png intro.mp4 --preset spin --format reel
python scripts/render.py logo.png wordmark.mp4 --preset glide --format wide --color "#5536DA"
```

| Option | Values |
| --- | --- |
| Motion | `spin` for symbols or `glide` for wordmarks |
| Frame | `reel` 1080×1920, `square` 1080×1080, `wide` 1920×1080 |
| Extras | `--mute` for silence, `--preview` for one-third resolution |

Use a fresh output name. The camera intentionally pushes through the artwork halfway, then settles on the complete logo. The agent instructions are in [SKILL.md](SKILL.md). For terminal use with just the small ZIP, install Pillow and NumPy separately.

**شنو الحركة اللي تحب نضيفها؟** افتح Issue واقترحها. وإذا استفدت من المشروع، نجمتك تساعد غيرك يلكاه.

Code and instructions are MIT licensed. The SRJ mark and demo are excluded from the license.
