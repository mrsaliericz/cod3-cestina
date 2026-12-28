# Čeština pro Call of Duty 3 (Xbox 360)

Neoficiální fanouškovský překlad textů a titulků: mise, filmy, menu, zbraně, encyklopedie i multiplayer.
Hovorový styl, vojáci mluví jako vojáci. Dabing zůstává anglický.

> **Než začneš hrát**
>
> - **Čeština byla úspěšně otestovaná na PC rekompilaci
>   [Call of Duty 3 - XEX Recomp V2](https://github.com/TGP482/CallofDuty3-XEXRecomp/releases/tag/V2):** hlavní menu,
>   začátek první mise a jeden zápas multiplayeru.
> - **Celá hra ještě nebyla důkladně otestovaná.** Mise 2–14 zatím nikdo s češtinou celé neprošel.
> - **Jde o AI překlad** (Claude). Může v něm být nepřesná, nepřirozená nebo příliš dlouhá věta.
> - **Texty jsou volně přístupné a opravit je může kdokoliv.** Každá ruční korektura je vítaná, viz [Oprava překladu](#oprava-překladu).

## Co potřebuješ

- **Vlastní kopii hry** pro Xbox 360 ve verzi USA, Europe, rozbalenou do složky (`default.xex`, `sp`, `mp` ...).
  Soubory hry tady nejsou a nebudou.
- **Python 3.8 nebo novější** z [python.org](https://www.python.org/downloads/). Žádné další knihovny nejsou potřeba.
- Asi 500 MB volného místa na zálohu originálů.

Na skutečném Xboxu 360 ani v emulátoru čeština vyzkoušená není.

## Instalace

1. Stáhni tento repozitář (Code → Download ZIP) a rozbal ho.
2. Zavři hru.
3. V jeho složce otevři příkazový řádek a zadej cestu ke složce s daty hry, u XEX Recomp je to `assets`:

   ```
   python sestavit.py "D:\Hry\CoD3-XEXRecomp\assets" --instalovat
   ```

Skript nejdřív ověří verzi hry, zazálohuje originály do `cestina-zaloha` a pak češtinu nainstaluje.
Po stažení novější verze překladu stačí příkaz spustit znovu.

| Příkaz | Co udělá |
|---|---|
| `python sestavit.py "složka hry"` | sestaví české soubory do složky `vystup`, hru nemění |
| `... --vystup "složka"` | sestaví je jinam |
| `... --instalovat` | zazálohuje originály a nainstaluje češtinu |
| `... --obnovit` | vrátí originály ze zálohy |
| `... --originaly originaly.txt` | vypíše očíslované anglické texty pro porovnání |

## Co zůstává anglicky

- názvy zbraní, vozidel a map, německé a francouzské hlášky
- texty pro PlayStation 2, které se na Xboxu 360 nezobrazí
- položky, které do menu přidává sama rekompilace (Quit, Recomp Settings, Mouse and Keyboard, Extended Controls)

## Oprava překladu

Pomoct může každý, kdo bude chtít:

- **Nechceš nic instalovat?** Založ [Issue](../../issues) a napiš, kde ve hře je chyba a jak by měl text znít. Nejlépe i se snímkem obrazovky.
- **Chceš text rovnou opravit?** Otevři soubor ve složce `preklad`, klikni na tužku, uprav řádek a pošli Pull request.

Texty jsou ve složce `preklad`, na každém řádku `číslo<TAB>text`. Skript při sestavení na chyby v zápisu upozorní.

- Číslo ani tabulátor neměň.
- Zachovej značky jako `[VERB_USE]`, `~x`, `%s`, `\n` a čísla se svislítky na začátku titulků. To je časování.
- `|` uvnitř titulku je nový řádek.
- Písmo hry nemá typografické uvozovky, pomlčku ani výpustku. Piš `"`, `-` a `...`.
- Anglický výpis z `--originaly` nikam nenahrávej, je to obsah hry.

## Jak to funguje

Texty jsou uložené v souborech `.cod`. Skript v nich vymění anglické texty za české a do písem hry doplní
chybějící písmena (č, ď, ě, ň, ř, š, ť, ů, ž), která složí z písmen a háčků, jež už v písmu jsou.

## Právní poznámka

Projekt nemá nic společného s Activision ani Treyarch a není jimi schválený. Call of Duty je ochranná známka
společnosti Activision. Repozitář neobsahuje soubory hry a ke hraní je potřeba vlastní kopie.
