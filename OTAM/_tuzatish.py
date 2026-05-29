#!/usr/bin/env python3
"""Fayllardagi tasodifiy kirill harflarni o'zbek lotin ekvivalentiga aylantiradi."""
import sys, glob, os

CYR2LAT = {
    'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'yo','ж':'j','з':'z',
    'и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r',
    'с':'s','т':'t','у':'u','ф':'f','х':'x','ц':'ts','ч':'ch','ш':'sh','щ':'sh',
    'ъ':"'",'ы':'i','ь':'','э':'e','ю':'yu','я':'ya','қ':'q','ғ':'g','ҳ':'h','ў':"o'",
    'і':'i','ї':'yi','є':'ye','ј':'j','ҷ':'j','ң':'ng','ҡ':'q','һ':'h','ә':'a','ө':'o','ұ':'u','ү':'u',
    'А':'A','Б':'B','В':'V','Г':'G','Д':'D','Е':'E','Ё':'Yo','Ж':'J','З':'Z',
    'И':'I','Й':'Y','К':'K','Л':'L','М':'M','Н':'N','О':'O','П':'P','Р':'R',
    'С':'S','Т':'T','У':'U','Ф':'F','Х':'X','Ц':'Ts','Ч':'Ch','Ш':'Sh','Щ':'Sh',
    'Ъ':"'",'Ы':'I','Ь':'','Э':'E','Ю':'Yu','Я':'Ya','Қ':'Q','Ғ':'G','Ҳ':'H','Ў':"O'",
    'І':'I','Ї':'Yi','Є':'Ye','Ј':'J','Ҷ':'J','Ң':'Ng','Һ':'H','Ә':'A','Ө':'O','Ұ':'U','Ү':'U',
}

# Olib tashlanadigan ko'rinmas belgilar (soft hyphen, zero-width, BOM)
REMOVE = {'\u00ad', '\u200b', '\u200c', '\u200d', '\u200e', '\u200f', '\ufeff'}


def fix_text(t):
    out = []
    for ch in t:
        if ch in REMOVE:
            continue
        out.append(CYR2LAT.get(ch, ch))
    return ''.join(out)

def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), '*-bob.md')))
    total = 0
    for f in files:
        with open(f, encoding='utf-8') as fh:
            src = fh.read()
        fixed = fix_text(src)
        changed = sum(1 for a, b in zip(src, src) if a in CYR2LAT)
        cyr_count = sum(1 for ch in src if ch in CYR2LAT)
        if fixed != src:
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(fixed)
            print(f"{os.path.basename(f)}: {cyr_count} ta kirill harf tuzatildi")
            total += cyr_count
        else:
            print(f"{os.path.basename(f)}: toza (o'zgartirish yo'q)")
    print(f"Jami: {total} ta harf tuzatildi")

if __name__ == '__main__':
    main()
