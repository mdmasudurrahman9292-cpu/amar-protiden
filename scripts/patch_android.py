# Runs in CI after `npx cap add android`.
# 1) adds the permissions needed for reminders that fire even when the app is closed
# 2) sets the app name and a teal launcher icon (best effort; never fails the build)
import os, re

base = 'android/app/src/main'
man = base + '/AndroidManifest.xml'
s = open(man, encoding='utf-8').read()
perms = ['POST_NOTIFICATIONS', 'SCHEDULE_EXACT_ALARM', 'USE_EXACT_ALARM',
         'RECEIVE_BOOT_COMPLETED', 'VIBRATE', 'WAKE_LOCK']
add = ''.join('    <uses-permission android:name="android.permission.%s" />\n' % p
              for p in perms if ('android.permission.%s' % p) not in s)
s = s.replace('<application', add + '    <application', 1)
open(man, 'w', encoding='utf-8').write(s)
print('manifest patched')

try:
    sx = base + '/res/values/strings.xml'
    t = open(sx, encoding='utf-8').read()
    t = re.sub(r'(<string name="app_name">)[^<]*(</string>)', r'\1আমার প্রতিদিন\2', t)
    t = re.sub(r'(<string name="title_activity_main">)[^<]*(</string>)', r'\1আমার প্রতিদিন\2', t)
    open(sx, 'w', encoding='utf-8').write(t)
    bg = base + '/res/values/ic_launcher_background.xml'
    if os.path.exists(bg):
        b = open(bg, encoding='utf-8').read()
        b = re.sub(r'#[0-9A-Fa-f]{6}', '#FFFFFF', b)
        open(bg, 'w', encoding='utf-8').write(b)
    from PIL import Image
    src = Image.open('icon-512.png').convert('RGBA')
    sizes = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216),
             'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}
    for d, (std, fg) in sizes.items():
        folder = base + '/res/mipmap-' + d
        if not os.path.isdir(folder):
            continue
        icon = src.resize((std, std), Image.LANCZOS)
        icon.save(folder + '/ic_launcher.png')
        icon.save(folder + '/ic_launcher_round.png')
        canvas = Image.new('RGBA', (fg, fg), (0, 0, 0, 0))
        inner = src.resize((int(fg * 0.62), int(fg * 0.62)), Image.LANCZOS)
        off = (fg - inner.size[0]) // 2
        canvas.paste(inner, (off, off))
        canvas.save(folder + '/ic_launcher_foreground.png')
    print('name and icons set')
except Exception as e:
    print('icon/name step skipped:', e)
