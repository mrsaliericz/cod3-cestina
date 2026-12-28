#!/usr/bin/env python3
"""Sestaví českou verzi Call of Duty 3 (Xbox 360) z vlastní kopie hry.

  python sestavit.py "D:\\Hry\\CoD3\\assets"                sestaví české soubory do složky vystup
  python sestavit.py "D:\\Hry\\CoD3\\assets" --instalovat   zazálohuje originály a češtinu nainstaluje
  python sestavit.py "D:\\Hry\\CoD3\\assets" --obnovit      vrátí originály ze zálohy
"""
import argparse, hashlib, json, os, re, shutil, sys
from collections import Counter
from pathlib import Path

from nastroje import cod, pismo, strt

ZDE = Path(__file__).resolve().parent
ZALOHA = 'cestina-zaloha'
MISE = 'saint_lo island nightd mayenne fuelplnt laison falaise blkbrn crssrds hostage forest mace2 stbert chambois credits'.split()
# Pořadí, ve kterém jsou očíslované texty ve složce preklad. Neměnit!
PORADI = [f'sp/{m}/{m}.cod' for m in MISE] + ['sp/global.cod', 'sp/frontend.cod', 'mp/global.cod', 'mp/loadscr.cod', 'mp/fend.cod']
POVOLENE = 'áéíóúýÁÉÍÓÚÝÊêÂâôÔàäöüÄÖÜß®©'


def konec(zprava):
    sys.exit('CHYBA: ' + zprava)


def otisk(cesta):
    h = hashlib.sha256()
    with open(cesta, 'rb') as f:
        while blok := f.read(1 << 20):
            h.update(blok)
    return h.hexdigest()


def zdroje(hra, otisky):
    """Najde originální soubory (ve hře, nebo v záloze) a ověří, že jde o podporovanou verzi."""
    out = {}
    for jm, spravny in otisky.items():
        nalezene = [c for c in (hra / ZALOHA / jm, hra / jm) if c.is_file()]
        if not nalezene:
            konec(f'Ve složce hry chybí {jm}. Zadej složku, ve které jsou default.xex, sp a mp.')
        for c in nalezene:
            if otisk(c) == spravny:
                out[jm] = c
                break
        else:
            konec(f'{jm} není originál z podporované verze hry (USA, Europe), nebo už je upravený a chybí záloha.')
    return out


def nacti_originaly(soubory):
    cisla = {}
    for jm in PORADI:
        for _, s in strt.load(cod.Cod(str(soubory[jm])).getstr()):
            cisla.setdefault(s, len(cisla))
    return cisla


def text(s):
    return s.decode('cp1252', 'replace').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')


def znacky(s):
    return Counter(re.findall(r'\[[A-Z0-9_]+\]|~[a-z0-9_]+|%\w+|\\n', s))


def casovani(s):
    return (re.match(r'(?:[\d.]+\|){1,2}', s) or [''])[0]


def znak_ok(c):
    return c in pismo.CZ1250 or ' ' <= c <= '~' or c in POVOLENE


def nacti_preklad(slozka, originaly):
    preklad, kde, chyby = {}, {}, []
    for f in sorted(slozka.glob('*.txt')):
        for n, radek in enumerate(f.read_text(encoding='utf-8-sig').split('\n'), 1):
            if not radek:
                continue
            misto = f'{f.name}, řádek {n}'
            cislo, tab, v = radek.partition('\t')
            if not tab or not cislo.isdigit() or int(cislo) not in originaly:
                chyby.append(f'{misto}: řádek musí mít tvar číslo<TAB>text a platné číslo')
                continue
            k = int(cislo)
            if k in kde:
                chyby.append(f'{misto}: text {k} už je v {kde[k]}')
            if znacky(v) != znacky(originaly[k]):
                chyby.append(f'{misto}: nesedí značky, originál má {sorted(znacky(originaly[k]).elements())}')
            if casovani(v) != casovani(originaly[k]):
                chyby.append(f'{misto}: časování na začátku musí být "{casovani(originaly[k])}"')
            spatne = {c for c in v if not znak_ok(c)}
            if spatne:
                chyby.append(f'{misto}: písmo hry nemá znaky {" ".join(sorted(spatne))}')
            kde[k], preklad[k] = misto, v.replace('\\n', '\n')
    if chyby:
        konec('Překlad obsahuje chyby:\n  ' + '\n  '.join(chyby))
    return preklad


def zakoduj(s):
    return b''.join(c.encode('cp1250' if c in pismo.CZ1250 else 'cp1252') for c in s)


def uloz(c, cil):
    """Zapíše vedle a teprve hotový soubor přehodí na místo."""
    cil.parent.mkdir(parents=True, exist_ok=True)
    tmp = cil.with_name(cil.name + '.tmp')
    c.save(str(tmp))
    os.replace(tmp, cil)


def sestav(soubory, cisla, preklad, cil):
    print('Vytvářím česká písma (chvíli to trvá)...')
    pisma = {}
    for jm, st, ot, sg, og in pismo.FONTS:
        c = cod.Cod(str(soubory[jm]))
        tab, tex = pismo.cesky(bytes(c.raw(st)[ot:ot + pismo.TAB]), bytes(c.raw(sg)[og:og + pismo.TEX]))
        pisma.setdefault(jm, []).extend([(st, ot, tab), (sg, og, tex)])
    for jm, cesta in soubory.items():
        c = cod.Cod(str(cesta))
        banka = c.getstr()
        texty = [s for _, s in strt.load(banka)]
        nove = [zakoduj(preklad[cisla[s]]) if cisla.get(s) in preklad else s for s in texty]
        nova = strt.build(banka, nove)
        assert [s for _, s in strt.load(nova)] == nove, jm
        c.setstr(nova)
        sekce = {}
        for k, posun, data in pisma.get(jm, []):
            x = sekce.setdefault(k, c.raw(k))
            x[posun:posun + len(data)] = data
        for k, x in sekce.items():
            c.set(k, x)
        uloz(c, cil / jm)
        print(f'  {jm}: {sum(a != b for a, b in zip(texty, nove))} textů')


def obnov(hra, otisky):
    for jm, spravny in otisky.items():
        z = hra / ZALOHA / jm
        if not z.is_file() or otisk(z) != spravny:
            konec(f'V záloze chybí nebo je poškozený {jm}. Nic jsem nezměnil.')
    for jm in otisky:
        tmp = hra / (jm + '.tmp')
        shutil.copyfile(hra / ZALOHA / jm, tmp)
        os.replace(tmp, hra / jm)
    print(f'Originály jsou zpět. Zálohu ve složce {ZALOHA} můžeš smazat.')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('hra', type=Path, help='složka s rozbalenou hrou (default.xex, sp, mp)')
    p.add_argument('--vystup', type=Path, default=ZDE / 'vystup', help='kam sestavit české soubory')
    r = p.add_mutually_exclusive_group()
    r.add_argument('--instalovat', action='store_true', help='nainstaluje češtinu přímo do hry')
    r.add_argument('--obnovit', action='store_true', help='vrátí původní soubory')
    r.add_argument('--originaly', type=Path, metavar='SOUBOR', help='jen vypíše očíslované anglické texty pro porovnání')
    a = p.parse_args()
    otisky = json.loads((ZDE / 'otisky.json').read_text(encoding='utf-8'))
    if a.obnovit:
        return obnov(a.hra, otisky)
    if not a.instalovat and a.vystup.resolve() == a.hra.resolve():
        konec('Výstup nesmí být složka hry. Pro instalaci použij --instalovat.')

    print('Kontroluji soubory hry...')
    cesty = zdroje(a.hra, otisky)
    cisla = nacti_originaly(cesty)
    originaly = {k: text(s) for s, k in cisla.items()}
    if a.originaly:
        a.originaly.write_text(''.join(f'{k}\t{v}\n' for k, v in originaly.items()), encoding='utf-8')
        print(f'Zapsáno: {a.originaly}. Soubor nezveřejňuj, je to obsah hry.')
        return
    preklad = nacti_preklad(ZDE / 'preklad', originaly)
    print(f'Přeloženo {len(preklad)} z {len(originaly)} textů.')
    if a.instalovat:
        for jm, c in cesty.items():
            z = a.hra / ZALOHA / jm
            if c != z:
                z.parent.mkdir(parents=True, exist_ok=True)
                tmp = z.with_name(z.name + '.tmp')
                shutil.copyfile(c, tmp)
                os.replace(tmp, z)
        print(f'Originály jsou zazálohované ve složce {ZALOHA}.')
    cil = a.hra if a.instalovat else a.vystup
    sestav(cesty, cisla, preklad, cil)
    print(f'Hotovo: {cil}')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    main()
