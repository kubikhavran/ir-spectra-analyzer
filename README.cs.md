# IR Spectra Analyzer

[English version](README.md)

IR Spectra Analyzer je desktopový program pro interpretaci infračervených spekter. Otevře
spektra uložená v programu Thermo Fisher OMNIC, pomůže označit píky a přiřadit je k vibracím,
porovná spektrum s očekávanou strukturou, vyhledá podobná spektra v knihovně referencí
a výsledek zapíše do PDF reportu nebo do několika řádků textu pro protokol. Program vznikl
pro každodenní práci v chemické laboratoři, kde se spektrum dříve tisklo a popisovalo ručně.

Program pracuje offline. Síť používá jediná funkce, a to volitelný import referenčních
spekter z NIST WebBook.

![Hlavní okno](docs/screenshots/main-window.png)

---

## Obsah

- [Co program umí](#co-program-umí)
- [Instalace](#instalace)
- [První práce s programem](#první-práce-s-programem)
- [Hlavní okno](#hlavní-okno)
- [Práce se spektrem](#práce-se-spektrem)
- [Píky](#píky)
- [Vibrace](#vibrace)
- [Struktury a editor molekul](#struktury-a-editor-molekul)
- [Interpretace: funkční skupiny a souhrn](#interpretace-funkční-skupiny-a-souhrn)
- [Knihovna referencí a porovnávání](#knihovna-referencí-a-porovnávání)
- [Reporty a export](#reporty-a-export)
- [Hromadné zpracování](#hromadné-zpracování)
- [Projekty](#projekty)
- [Jazyk, vzhled a rozložení](#jazyk-vzhled-a-rozložení)
- [Klávesové zkratky](#klávesové-zkratky)
- [Formáty souborů](#formáty-souborů)
- [Omezení a co je dobré vědět](#omezení-a-co-je-dobré-vědět)
- [Řešení potíží](#řešení-potíží)
- [Pro vývojáře](#pro-vývojáře)
- [Licence a poděkování](#licence-a-poděkování)

---

## Co program umí

Program čte spektra uložená jako OMNIC `.spa` nebo jako JCAMP-DX (`.jdx`, `.dx`). Píky se
hledají automaticky, s posuvníkem citlivosti, nebo se označují ručně, a každému píku lze
přiřadit jednu či více vibrací z knihovny asi 330 rozsahů pásů. Knihovnu lze upravovat
a doplňovat vlastními položkami.

Vestavěný editor molekul umožňuje nakreslit strukturu vzorku. Nakreslená struktura se využívá
dvojím způsobem: seznam vibrací lze zúžit na pásy, které mohou skupiny dané struktury
vykazovat, a každá z těchto skupin se zkontroluje proti spektru. Nezávisle na struktuře
program seřadí funkční skupiny nalezené ve spektru a připraví souhrn, který spojuje tyto
skupiny, shody z knihovny a vaše vlastní přiřazení.

Referenční spektra jsou uložena v místní knihovně, kterou naplníte vlastními soubory nebo
z NIST WebBook. Spektrum lze s knihovnou porovnat a přiřazení z podobného, už vyhodnoceného
spektra lze převzít.

Výsledek program předá jako PDF report (tři rozvržení strany), jako soubor CSV nebo Excel,
jako obrázek spektra PNG či SVG, nebo jako řádek textu, v jakém se píky uvádějí v
experimentálním protokolu. Složky se spektry nebo projekty lze zpracovat najednou. Rozhraní
včetně dialogů je v češtině i angličtině a má tmavý a světlý vzhled.

---

## Instalace

### Windows: instalátor

Nejjednodušší cesta, nevyžaduje znalost Pythonu.

1. Otevřete [stránku vydání](https://github.com/kubikhavran/ir-spectra-analyzer/releases/latest).
2. Stáhněte `IR-Spectra-Analyzer-Setup-<verze>.exe`.
3. Spusťte jej a projděte průvodce. Vytvoří položku v nabídce Start a, pokud to zaškrtnete,
   zástupce na ploše. Také přiřadí programu soubory `.irproj` a přidá jej do nabídky
   *Otevřít v programu* u souborů `.spa`, aniž by přebral roli výchozího programu od OMNIC.
4. Spusťte **IR Spectra Analyzer** z nabídky Start.

Instalátor zatím není podepsaný, takže SmartScreen ve Windows může zobrazit hlášení „Systém
Windows ochránil váš počítač“. Klikněte na **Další informace** a potom na **Přesto spustit**.

Odinstalovat lze v *Nastavení → Aplikace → Nainstalované aplikace → IR Spectra Analyzer*.
Knihovna a nastavení zůstávají ve složce vašeho uživatele (viz [Kde program ukládá data](#kde-program-ukládá-data))
a po novější instalaci se použijí znovu.

### macOS: obraz disku

1. Otevřete [stránku vydání](https://github.com/kubikhavran/ir-spectra-analyzer/releases/latest).
2. Stáhněte `IR-Spectra-Analyzer-<verze>-arm64.dmg`. Je určen pro Macy s Apple Silicon.
   Na Macu s procesorem Intel program sestavte ze zdrojových kódů (další část).
3. Otevřete obraz disku a přetáhněte **IR Spectra Analyzer** do složky **Aplikace**.
4. Obraz disku vysuňte a program spusťte z Launchpadu nebo přes Spotlight.

Aplikace není podepsaná, takže ji macOS může při prvním spuštění odmítnout hlášením, že ji
nelze otevřít, protože pochází od neidentifikovaného vývojáře, nebo že je poškozená. V Finderu
otevřete složku **Aplikace**, program klikněte pravým tlačítkem (nebo s klávesou Control),
zvolte **Otevřít** a potvrďte. Stačí to udělat jednou. Totéž lze provést v Terminálu:

```bash
xattr -rd com.apple.quarantine "/Applications/IR Spectra Analyzer.app"
```

### Linux, Macy s Intelem a spuštění ze zdrojových kódů

Pro tyto systémy instalátor není, ale program z nich lze spustit.

Potřebujete Python 3.11 nebo novější a git. PySide6 je záměrně omezen na verze pod 6.12,
protože verze 6.12.0 ukončí program pod Pythonem 3.11 po větším počtu překreslení popisků.
První instalace stáhne několik set megabajtů (Qt, RDKit, Matplotlib, SpectroChemPy)
a potřebuje asi 400 MB místa na disku.

S nástrojem [uv](https://github.com/astral-sh/uv):

```bash
git clone https://github.com/kubikhavran/ir-spectra-analyzer.git
cd ir-spectra-analyzer

uv venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
uv pip install -e .
```

Nebo s obyčejným pipem:

```bash
git clone https://github.com/kubikhavran/ir-spectra-analyzer.git
cd ir-spectra-analyzer

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e .
```

Program se spouští z aktivovaného prostředí:

```bash
python main.py                     # nebo: ir-spectra
python main.py cesta/ke/spektru.spa    # spustí se s už otevřeným souborem
```

Pokud chcete i nástroje pro testy a vývoj, použijte místo toho `pip install -e ".[dev]"`
(viz [Pro vývojáře](#pro-vývojáře)).

Na minimální instalaci Debianu nebo Ubuntu může Qt potřebovat několik systémových knihoven:
`sudo apt install libegl1 libgl1 libxkbcommon0 libdbus-1-3`. Pokud Qt hlásí, že nemůže načíst
platformní modul „xcb“, doinstalujte ještě `libxcb-cursor0`.

### Aktualizace

Novější instalátor nebo obraz disku nainstalujte přes starou verzi. Nastavení, knihovna
a projekty zůstanou zachovány. Při spouštění ze zdrojových kódů aktualizujte příkazem
`git pull` a potom zopakujte krok `pip install -e .`.

### Kde program ukládá data

Všechno, co si program o vás pamatuje, leží v jedné složce `.ir-spectra-analyzer` ve vašem
domovském adresáři (ve Windows `%USERPROFILE%\.ir-spectra-analyzer`):

| Soubor | Obsah |
|--------|-------|
| `projects.db` | databáze SQLite: knihovna referencí a knihovna vibrací včetně vašich vlastních položek |
| `settings.json` | nastavení, naposledy otevřené soubory, rozložení okna, předvolby reportů, uložené skupiny a upravené šablony struktur |

Soubory `.irproj` jsou tam, kam je uložíte. Zálohu uděláte zkopírováním složky při zavřeném
programu. Chcete-li začít od nuly, program zavřete a složku přejmenujte.

---

## První práce s programem

V repozitáři je ve složce `tests/fixtures` několik ukázkových spekter. K vyzkoušení se hodí
`atrcor.spa`, ATR spektrum methanolu.

1. **Otevřete spektrum.** *Soubor → Otevřít spektrum* (`Ctrl+O`) nebo soubor přetáhněte do
   okna. Zobrazí se graf a na kartě *Údaje* vpravo je vidět, co se přečetlo z hlavičky souboru.
2. **Najděte píky.** Na liště klikněte na **Najít píky**. Je-li jich příliš mnoho nebo málo,
   posuňte posuvník **Citlivost** vedle tlačítka; hned po nalezení se píky při tažení
   posuvníku přepočítávají.
3. **Přiřaďte vibrace.** Vyberte pík, buď kliknutím na jeho popisek v grafu, nebo na jeho
   řádek v tabulce *Píky* dole. Kliknutí na vibraci v seznamu vlevo jen ukáže rozsah, kde se
   může objevit. Dvojklikem (nebo klávesou `Enter`) ji přiřadíte vybranému píku.
4. **Nakreslete strukturu.** Na kartě *Struktura* vpravo dvakrát klikněte do prázdné plochy.
   Nakreslete molekulu nebo vložte SMILES a potvrďte tlačítkem *OK*. V seznamu vibrací vlevo
   přepněte uspořádání na **Podle nakreslené struktury**: zůstanou jen vibrace, které mohou
   skupiny vaší molekuly vykazovat, a jejich pásy jsou vyznačeny nahoře ve spektru.
5. **Prohlédněte si interpretaci.** Karta *Funkční skupiny* seřadí skupiny nalezené ve
   spektru a zkontroluje proti němu skupiny vaší struktury. Karta *Souhrn* podává krátké
   shrnutí.
6. **Porovnejte s referencemi.** Obsahuje-li knihovna spektra, klikněte na **Porovnat
   s knihovnou** (`Ctrl+M`). Karta *Shody* vypíše nejpodobnější spektra a jedno z nich umí
   překreslit přes vaše.
7. **Exportujte.** Klikněte na **Export** (`Ctrl+E`) a zvolte PDF report, soubor CSV či
   Excel nebo obrázek. Tlačítko *Kopírovat zápis IR* nad tabulkou píků vloží seznam píků do
   schránky ve tvaru, jaký se používá v protokolech.
8. **Uložte projekt.** *Soubor → Uložit projekt* (`Ctrl+S`) uloží spektrum, píky, přiřazení,
   strukturu a údaje do jednoho souboru `.irproj`, takže později pokračujete přesně tam,
   kde jste skončili.

---

## Hlavní okno

Názvy nabídek a tlačítek v tomto textu odpovídají české verzi rozhraní. Jazyk se přepíná
tlačítky **CZ | EN** v pravém dolním rohu.

Okno se skládá z těchto částí. Všechny panely lze přetáhnout jinam, oddělit do samostatného
okna nebo zavřít. Zavřený panel vrátí nabídka *Zobrazení* a původní uspořádání obnoví
*Zobrazení → Obnovit rozložení panelů*. Rozložení se mezi spuštěními pamatuje.

| Část | Kde | K čemu slouží |
|------|-----|---------------|
| Lišta nástrojů | nahoře | otevření a uložení, zpět a znovu, nástroje, hledání píků, korekce baseline, porovnání s knihovnou, export |
| Graf | uprostřed | spektrum, popisky píků a nad ním pruh s volbami zobrazení |
| Vibrace | vlevo | knihovna vibrací, ze které se přiřazují vibrace k píkům |
| Údaje | vpravo | název vzorku, identifikátor souboru, operátor a přístroj (tyto čtyři lze upravit) a datum, zákazník, číslo zakázky a komentář přečtené ze souboru |
| Shody | vpravo | výsledek hledání v knihovně referencí |
| Funkční skupiny | vpravo | seřazené funkční skupiny a kontrola nakreslené struktury |
| Souhrn | vpravo | souhrn analýzy na jednom místě |
| Struktura | vpravo | struktura patřící ke spektru |
| Píky | dole | tabulka píků a jejich přiřazení |
| Stavový řádek | dole | hodnoty pod ukazatelem, počet píků a přiřazených píků, jednotka zobrazená v grafu, stav baseline, skryté popisky, přepínač jazyka |

Prázdné okno ukazuje úvodní stránku s tlačítky *Otevřít spektrum*, *Otevřít projekt*
a seznamem naposledy použitých souborů. *Soubor → Nové okno* (`Ctrl+Shift+N`) otevře druhé
okno, takže vedle prvního spektra může zůstat otevřené další. Když do okna přetáhnete
několik souborů, první se otevře v něm a každý další ve vlastním okně.

---

## Práce se spektrem

**Otevření.** *Soubor → Otevřít spektrum* čte `.spa`, `.jdx` a `.dx`, *Soubor → Otevřít
projekt* čte `.irproj`. Soubory lze také přetáhnout do okna, použít *Soubor → Naposledy
otevřené*, otevřít z průzkumníka souborů pomocí programu nebo zadat na příkazové řádce.

**Nástroje.** Čtyři nástroje se přepínají na liště nebo klávesou:

| Nástroj | Klávesa | Použití |
|---------|---------|---------|
| Výběr | `S` | kliknutím na pík nebo jeho popisek jej vyberete |
| Lupa | `Z` | tažením obdélníku přiblížíte |
| Posun | `P` | tažením posunete pohled, kolečko myši přibližuje |
| Přidat pík | `A` | kliknutím na bod spektra jej označíte |

**Volby zobrazení.** Nad grafem jsou tlačítka pro okna vlnočtů *Celé*, *4000–2000* a
*2000–400* a tlačítko *Dělený pohled*, které zobrazí oblast otisku prstu (400–2000 cm⁻¹)
rozšířeně vedle zbytku. Volba *Jednotka* překreslí spektrum jako absorbanci nebo
transmitanci; mění se jen zobrazení, ne data, a nabízí se pouze pro tyto dvě jednotky.
Nabídka *Zobrazení* zapíná **nitkový kříž**, tenkou čáru, která sleduje křivku a ukazuje
hodnoty pod ukazatelem, a **Uklidit popisky**, které skryje popisky slabších píků tam, kde by
se překrývaly. Skryté popisky se vrátí při přiblížení a vybrané či přiřazené píky se
zobrazují vždy.

**Baseline.** *Korekce baseline* odečte od absorbančního spektra základní linii
(rubber-band). U transmitančního spektra se základní linií místo toho dělí, takže výsledek je
stále v procentech transmitance se základní linií na 100 %. Krok lze vrátit klávesou `Ctrl+Z`.

**Zpět.** Přidání, smazání a přiřazení píků, korekci baseline a změny struktury lze vrátit
i zopakovat (`Ctrl+Z`, `Ctrl+Y`). Nabídka Úpravy a popisky tlačítek na liště pojmenují
daný krok.

---

## Píky

**Hledání.** *Najít píky* používá vyhledávání píků ze SciPy. Práh je relativní k rozsahu
intenzity samotného spektra a posuvník jej škáluje od 1 do 10. V transmitančních spektrech se
hledají minima a v absorbančních maxima; které z toho platí, se čte z jednotky uložené
v souboru. Píky, které už mají přiřazení, se při dalším hledání zachovají. *Smazat píky*
odstraní všechny píky a lze je vrátit zpět.

**Ručně.** V nástroji *Přidat pík* kliknutí označí přesně bod pod ukazatelem, takže lze
označit i ramena a pásy vzdálené jen několik vlnočtů. Podržením `Ctrl` se popisek přichytí
na maximum pásu. `Shift`+klik na popisek daný pík smaže a `Delete` smaže vybrané píky.

**Popisky.** Popisky lze přetahovat. *Rozmístit popisky* rozloží překrývající se popisky.
Report a export obrázku používají polohy popisků tak, jak je vidíte na obrazovce.

**Tabulka píků.** Každý řádek ukazuje polohu, intenzitu, relativní sílu pásu (vs, s, m, w)
a přiřazené vibrace. Dvojklikem na řádek upravíte text vibrace u daného píku. Editor nabízí
řecká písmena a dolní a horní indexy používané v názvech pásů. *Kopírovat vše* vloží celou
tabulku do schránky a *Kopírovat zápis IR* zkopíruje seznam píků tak, jak se píše
v protokolu nebo v článku:

```
IR (cm⁻¹): 3340 (s, ν(OH)), 1715 (vs, ν(C=O)).
```

---

## Vibrace

Panel **Vibrace** obsahuje asi 330 rozsahů pásů, každý s názvem, například `ν(C=O) ester`,
a typickým rozsahem v cm⁻¹. Seznam lze uspořádat třemi způsoby:

- *Seskupeno podle typu*: sbalitelné sekce pro valenční, deformační a mimorovinné vibrace,
  kývavé a vějířovité vibrace, overtony, vibrace kruhů a chránicí skupiny. Vibrace, které se
  hodí k vybranému píku, jsou shromážděny nahoře.
- *Seřazeno podle vlnočtu*: jeden souvislý seznam.
- *Podle nakreslené struktury*: jen vibrace, které mohou skupiny nakreslené struktury
  vykazovat, jedna barevná sekce pro každou skupinu.

Rozbalovací nabídka nad seznamem zúží seznam na vibrace jedné funkční skupiny a pole
*Hledat vibraci…* hledá podle názvu. Kliknutí na vibraci vyznačí její rozsah ve spektru, je-li
zaškrtnuto *Zobrazovat rozsah vibrace ve spektru*. K přiřazení vybranému píku vibraci
dvakrát klikněte, stiskněte `Enter` nebo použijte tlačítko **Přiřadit píku** pod seznamem. Pík
může mít vibrací několik.

**Vlastní vibrace.** *Přidat vlastní vibraci…* se zeptá na popis, rozsah, kategorii
a volitelnou poznámku, například odkaz na literaturu. Rozsah lze napsat do dvou číselných
polí nebo nastavit posuvníkem mezi nimi, který je kreslen jako osa spektra. V poli popisu
lze vkládat řecká písmena a dolní a horní indexy. Každou vibraci, vestavěnou i vlastní, lze
změnit (pravé tlačítko a *Upravit…*, nebo `F2`) či smazat. Přejmenování vibrace ji přejmenuje
i u píků otevřeného projektu, které ji nesou, a *Obnovit výchozí vestavěné vibrace…* vrátí
dodanou knihovnu, aniž by se dotklo vašich položek.

**Odkud některé pásy pocházejí.** 86 položek knihovny přibylo po vyhodnocení spekter
z laboratoře společně s jejich strukturami. Pás byl přijat jen tehdy, když byl přiřazen
alespoň ve třech spektrech ve shodné poloze a skupina byla ve struktuře přítomna. Každý z těchto
pásů byl potom ověřen proti veřejným referenčním spektrům z NIST WebBook (sbírka Coblentz
Society) a proti literatuře a třináct jich bylo vyřazeno, protože je kontrola vyvrátila.
Popis takové položky, zobrazený v nápovědě, říká, čím je podložena.

---

## Struktury a editor molekul

Každý projekt může nést strukturu vzorku. Dvojklikem na panel struktury otevřete editor
a nakreslete molekulu nebo do něj vložte SMILES (`Ctrl+V` funguje i na kreslicí ploše).
Struktura se zobrazuje vedle spektra, je v PDF reportu i v exportu do Excelu a využívá ji
interpretace popsaná v další části.

![Editor molekul](docs/screenshots/molecule-editor.png)

### Kreslení

Editor pracuje s RDKit a nepotřebuje síť. Má nástroje pro jednoduché, dvojné a trojné vazby,
klínové, čárkované, vlnovkové a tučné vazby, uhlíkové řetězce, kruhy, atomy a funkční
skupiny. Když je ukazatel nad atomem, klávesa změní prvek (`C`, `O`, `N`, `S`, `P`, `F`,
`I`, `H`, `B`, `L` pro Cl, `R` pro Br), `+` a `-` změní náboj a `Enter` otevře pole pro popis
skupiny. Nad vazbou nastaví `1`, `2` a `3` řád, `W`, `H`, `U` a `B` klínovou, čárkovanou,
vlnovkovou a tučnou vazbu a `Del` vazbu odstraní. Editor dále obsahuje periodickou tabulku,
náboje, izotopy, radikály, otáčení a překlápění, *Uspořádat 2D*, zpět a znovu, živý řádek se
vzorcem, molekulovou hmotností, přesnou hmotností a DBE a popisky R/S a E/Z. Nabídka *Další*
umí kopírovat SMILES, MOL blok, InChI a InChIKey, kopírovat kresbu jako obrázek, otevírat
soubory MOL a SDF, ukládat soubor MOL a zobrazit všechny vodíky. Druhá karta ukazuje SMILES
jako text a umožňuje jej zadat.

### Šablony

Stránka **Šablony** vlevo obsahuje více než čtyřicet šablon kruhů (cykloalkany, benzen
a kondenzované soustavy, řada heteroaromatických kruhů, nasycené kruhy s O a N, židličky
a cukry) a asi třicet funkčních a chránicích skupin (`-OH`, `-COOH`, `-NO₂`, `-CF₃`, `-OMe`,
`-OAc`, `-Boc`, `-TBS`, `-TIPS`, `-Ts` a další). Vyberte šablonu a kliknutím na atom nebo
vazbu ji připojte, kliknutím na prázdné místo ji položíte. Skupinu lze také vytáhnout
z atomu a tím zadat směr její vazby. Šablony lze upravovat: *Upravit šablonu…* (nebo pravé
tlačítko na šabloně) ji otevře k překreslení a *Obnovit výchozí* vrátí původní.

### Soli a směsi

Lze nakreslit několik molekul vedle sebe, například amin s HCl, sodné soli nebo solváty.
Informační řádek ukazuje vzorec každé složky (`C₂H₇N · HCl`), celkový náboj, přesnou
hmotnost a DBE. Stránka **Soli** přidává běžné protiionty a rozpouštědla.

### Kopírování částí, vlastní skupiny

Vyberte atomy, stiskněte `Ctrl+C`, potom `Ctrl+V` a klikněte na atom: zkopírovaná část se
připojí přes atom, kterým byla původně navázána.

Stránka **Vlastní** uchovává vaše vlastní skupiny. Skupinu lze zadat jako zkratku (`OMe`,
`CO2Et`, `NHBoc`), jako kondenzovaný vzorec (`CH2CH2OH`) nebo jako SMILES s `*` v místě
napojení a pak ji opakovaně umísťovat na atomy. *Nakreslit novou…* otevře místo toho editor
v režimu skupiny: nakreslete skupinu a nástrojem `*` označte atom, kterým se napojuje.
Kresba bez `*` se uloží jako celý stavební blok, který se vkládá samostatně. Uložené skupiny
lze překreslit (*Upravit kresbu…*), odebrat, exportovat do souboru JSON a z něj importovat, což
je způsob, jak předat sadu skupin kolegovi.

---

## Interpretace: funkční skupiny a souhrn

### Funkční skupiny

Karta řadí 68 funkčních skupin a strukturních motivů, například karbonylové sloučeniny,
amidy, alkoholy, aminy, substituční vzory na aromátech, typy alkenů a alkylové řetězce. U každé
skupiny ukazuje nalezené i chybějící diagnostické pásy, zdroje a navržené vibrace pro vybraný
pík, které lze přiřadit jedním kliknutím. Pásy lze ve spektru zvýraznit, dokud je karta vpředu.

U 50 běžných skupin pochází skóre z malé neuronové sítě natrénované na veřejných spektrech
z NIST WebBook (sbírka Coblentz Society) se známými strukturami: pevné látky, filmy,
kapaliny, mully a roztoky, ale bez spekter v plynné fázi. Skupina se považuje za nalezenou od
55 %. Zbývající, vzácnější skupiny se posuzují jen podle oken pásů a zobrazují se nanejvýš
jako *možné*. Na 1 402 veřejných spektrech, která zůstala mimo trénink, analýza hlásila 4,8
skupiny na spektrum, zatímco ve skutečnosti jich bylo přítomno 4,4; 71 % hlášených skupin
bylo správně a 78 % přítomných skupin se našlo. Při posuzování jen podle oken pásů to
bylo 8,3 skupiny na spektrum, z nich 15 % správně, a našlo se 28 %. Tato čísla platí pro čistá
referenční spektra, proto výsledek berte jako nápovědu, nikoli jako verdikt.
`tools/train_fg_model.py` dokumentuje, jak byl model vytvořen, a `tools/fg_benchmark.py`
měření zopakuje na libovolné složce spekter se známými strukturami.

### Kontrola struktury

Má-li projekt strukturu, karta také porovná skupiny této struktury se spektrem a každou označí
jako nalezenou, nejistou nebo nevidenou. Vypíše silné pásy, které struktura nevysvětluje,
s obvyklými podezřelými: zbytek chloroformu nebo methanolu z nalitého filmu, voda
v KBr tabletě, atmosférický CO₂, neočekávaný pás karbonylu nebo O–H.

### Vibrace nakreslené struktury

Struktura se čte tak, jak by její části pojmenoval chemik. Rozpoznává se více než 120
skupin: estery podle typu, laktony a laktamy, amidy, karbamáty (Boc, Cbz, Fmoc), močoviny,
imidy, karbonáty, anhydridy, acetaly, azidy, nitráty, oximy, amidiny, řada heterocyklů,
sulfonamidy, boronáty, silylové skupiny, CF₃, t-Bu, OMe, geometrie alkenů, substituční vzory
benzenu a další. Etherový kyslík navázaný na C=O se rozpozná jako ester, ne jako ether vedle
ketonu, a amin nakreslený vedle své kyseliny (`… .Cl`) jako sůl. Seznam vibrací v režimu
*Podle nakreslené struktury* ukazuje právě vibrace těchto skupin a volba *Zobrazit pásy
struktury ve spektru* kreslí jejich rozsahy jako barevné pruhy nahoře v grafu, ve stejných
barvách jako sekce seznamu.

### Souhrn

Karta *Souhrn* je souhrn jen pro čtení. Spojuje shody z knihovny, funkční skupiny a vaše
vlastní přiřazení a ukazuje nejkonzistentnější obraz, potvrzené a nejisté rysy, rozpory mezi
důkazy a návrhy, co zkontrolovat dál.

---

## Knihovna referencí a porovnávání

Knihovna referencí je soubor spekter v místní databázi. Otevře se přes *Databáze → Knihovna
referencí…*.

**Plnění knihovny.**

- Soubory `.spa` nebo celou složku přetáhněte do dialogu (podsložky se zahrnou), nebo použijte
  *Importovat soubor...*.
- *Zvolit složku...* nastaví složku knihovny a *Synchronizovat složku* z ní naimportuje nová
  spektra.
- *Importovat z webu...* přijme adresu IR stránky NIST WebBook a naimportuje dané spektrum
  spolu s jeho skupenstvím, způsobem měření, tloušťkou vrstvy a rozlišením. Taková reference
  nemá místní soubor, proto pro ni není k dispozici *Otevřít v hlavním okně*.
- *Databáze → Přidat aktuální spektrum do knihovny referencí* zpřístupní otevřené spektrum
  pro hledání, aniž by se jeho soubor kopíroval do složky knihovny, a *Ukládané projekty
  automaticky přidávat do knihovny referencí* totéž udělá při každém uložení projektu.
- *Databáze → Hromadný import referencí...* naimportuje celou složku.

**Správa.** Řádky vyberete klávesou `Shift` nebo `Ctrl`, pak je lze přejmenovat (`F2`),
smazat (`Delete`) nebo otevřít spektrum v hlavním okně (`Enter`); popis se upravuje dvojklikem
na jeho buňku. Až pět vybraných spekter se v náhledu kreslí přes sebe. Patička ukazuje počet
položek, rozsah dat a poměr jednotek.

**Hledání.** *Porovnat s knihovnou* (`Ctrl+M`) porovná spektrum s knihovnou a naplní kartu
*Shody*. Každý výsledek má skóre pro celé spektrum a druhé jen pro oblast skeletu (otisku
prstu). Vysoké skóre skeletu při zřetelně nižším celkovém skóre je typické pro stejnou
sloučeninu s jiným substituentem a řádek pod seznamem uvádí pásy, které si obě spektra
nesdílejí. Filtr názvu nad seznamem hledání omezí a volba *Jen shody s uloženým projektem*
ponechá reference, které už jste vyhodnotili. Vybraný výsledek lze nakreslit přes spektrum;
posuvník nastavuje jeho průhlednost. V dialogu knihovny *Najít podobné aktuálnímu* seřadí
knihovnu podle otevřeného spektra a *Najít podobné vybranému* použije jako dotaz položku
knihovny.

**Převzetí přiřazení.** *Databáze → Nastavit složku vyhodnocených projektů…* určí složku
s projekty, které jste už vyhodnotili. Pokud obsahuje projekt se stejným názvem, jaký má
nalezená reference, tlačítko **Použít přiřazení ze shody** zkopíruje jeho přiřazení vibrací
na nejbližší píky otevřeného spektra, doplní jen píky, které ještě přiřazení nemají,
a strukturu zkopíruje jen tehdy, když ji otevřený projekt nemá. Je to rychlý začátek
vyhodnocování série podobných vzorků.

---

## Reporty a export

**Export** (`Ctrl+E`) nabízí čtyři věci.

**PDF report.** Report obsahuje spektrum, tabulku píků s přiřazenými vibracemi, údaje
a strukturu. Zobrazuje tu část spektra, která je v dané chvíli na obrazovce, takže chcete-li
detail, nejdřív přibližte. První strana má tři rozvržení:

- spektrum přes celou stranu, s názvem vzorku a strukturou uvnitř grafu (výchozí),
- spektrum uvnitř okrajů strany,
- jedna strana se spektrem nahoře a pod ním údaji, strukturou a dvousloupcovou tabulkou píků.

Lze zahrnout nebo vynechat údaje, tabulku píků a struktury, rozdělit osu X na 2000 cm⁻¹
a uvést všechny píky místo jen přiřazených. Kombinaci těchto voleb lze uložit jako pojmenovanou
předvolbu (*Uložit předvolbu...*).

**CSV.** Kompletní analýza (údaje, píky a spektrum vedle sebe), jen tabulka píků, nebo jen
data spektra, což je tvar pro Origin, MestReNova nebo Python. Desetinným oddělovačem je
tečka nebo čárka.

**Excel (`.xlsx`).** Píky s formátovanými čísly, filtrem a podbarvenými řádky, spektrum,
údaje s molekulou vedle nich a volitelně graf spektra.

**Obrázek spektra.** PNG s 300 dpi nebo SVG. *Úpravy → Kopírovat obrázek spektra*
(`Ctrl+Shift+C`) vloží stejný obrázek do schránky, připravený k vložení do protokolu nebo
prezentace.

Exporty používají jednotku zobrazenou v grafu. *Úpravy → Kopírovat zápis IR* a tlačítko nad
tabulkou píků zkopírují seznam píků pro protokol.

---

## Hromadné zpracování

Operace nad složkami jsou v nabídce *Databáze*. Ty tři, které vytvářejí soubory, se ptají na
výstupní složku a na to, co dělat, když soubor už existuje: přeskočit jej, přepsat jej nebo
nový soubor přejmenovat.

| Příkaz | Vstup | Výsledek |
|--------|-------|----------|
| Hromadný import referencí… | složka (s podsložkami) | spektra se přidají do knihovny referencí; soubory už dříve naimportované ze stejné cesty se přeskočí |
| Hromadný export PDF reportů… | složka se soubory `.spa` | jeden PDF report na spektrum; píky lze najít automaticky |
| Hromadné vytvoření projektů… | složka se soubory `.spa` | jeden `.irproj` na spektrum; píky lze najít automaticky |
| Hromadný export PDF z projektů… | soubory `.irproj` | jeden PDF report na projekt |

V *Hromadném exportu PDF z projektů…* nemusíte brát celou složku. *Zvolit soubory...* otevře
systémový dialog, kde vyberete konkrétní projekty pomocí `Ctrl`+klik nebo `Shift`+klik;
dialog pak vypíše všechny projekty z dané složky a zaškrtnuté budou jen vybrané. *Zvolit
složku...* zaškrtne všechny. Seznam lze filtrovat podle názvu, *Vybrat vše* a *Zrušit výběr*
působí na řádky, které filtr zobrazuje, a mezerník zaškrtne nebo odškrtne zvýrazněné řádky.
Exportují se jen zaškrtnuté projekty. Dva projekty se stejným názvem si nikdy nepřepíšou PDF.

---

## Projekty

Projekt (`.irproj`) obsahuje spektrum, píky s přiřazeními, korekci baseline, strukturu
a údaje. *Soubor → Uložit projekt* (`Ctrl+S`) zapisuje do otevřeného souboru a o název se
zeptá jen poprvé; *Uložit projekt jako…* (`Ctrl+Shift+S`) uloží pod novým názvem. Před
zavřením okna s neuloženými změnami se program zeptá.

Soubor je jediný dokument JSON v kódování UTF-8, čitelný a vhodný pro správu verzí. Ve
zkratce vypadá takto:

```json
{
  "format": "ir-spectra-analyzer-project",
  "version": 1,
  "project": {
    "name": "sample 12",
    "spectrum": { "wavenumbers": [...], "intensities": [...], "y_unit": "Absorbance", ... },
    "corrected_spectrum": null,
    "peaks": [ { "position": 1720.5, "intensity": 0.42, "vibration_labels": [...], ... } ],
    "smiles": "CC(=O)C",
    "mol_block": "...",
    "metadata": { "sample_name": "...", "operator": "...", "comments": "...", ... }
  }
}
```

---

## Jazyk, vzhled a rozložení

**Jazyk.** Tlačítka **CZ | EN** na pravém konci stavového řádku nebo *Zobrazení → Jazyk*
přepínají mezi češtinou a angličtinou. Změna se projeví okamžitě. Okna se postaví znovu
a zachovají otevřené spektrum, píky, strukturu i neuložené úpravy; jen historie kroků zpět
začíná znovu. Výchozí jazyk se řídí operačním systémem. Chemické názvy, například vibrací
a funkčních skupin, jsou data a nepřekládají se.

**Vzhled.** *Zobrazení → Vzhled* nabízí tmavý (výchozí), světlý nebo podle systému. *Světlé
pozadí spektra v tmavém režimu* ponechá graf bílý s černými osami, zatímco zbytek okna je
tmavý. Reporty, tabulky a exportované obrázky jsou vždy světlé.

**Rozložení.** Uspořádání panelů se pamatuje; *Zobrazení → Obnovit rozložení panelů* jej vrátí.

---

## Klávesové zkratky

| Zkratka | Akce |
|---------|------|
| `Ctrl+O` | otevřít spektrum (`.spa`, `.jdx`, `.dx`) |
| `Ctrl+S` | uložit projekt (poprvé se zeptá na název) |
| `Ctrl+Shift+S` | uložit projekt pod novým názvem |
| `Ctrl+Shift+N` | nové okno |
| `Ctrl+Z`, `Ctrl+Y` | zpět, znovu |
| `Ctrl+M` | porovnat spektrum s knihovnou referencí |
| `Ctrl+E` | export |
| `Ctrl+Shift+C` | zkopírovat obrázek spektra do schránky |
| `S`, `Z`, `P`, `A` | nástroj Výběr, Lupa, Posun a Přidat pík |
| `Delete` | smazat vybrané píky |
| `Enter` | přiřadit zvýrazněnou vibraci vybranému píku |
| `F2` | upravit zvýrazněnou vibraci |

V editoru molekul `Mezerník` přizpůsobí kresbu oknu, `Ctrl+C` a `Ctrl+V` kopírují a vkládají
části a klávesy nad atomy a vazbami jsou popsány v části
[Struktury a editor molekul](#struktury-a-editor-molekul). V knihovně referencí `Delete`,
`F2` a `Enter` smažou, přejmenují a otevřou vybrané položky.

---

## Formáty souborů

| Formát | Čtení | Zápis | Poznámka |
|--------|:-----:|:-----:|----------|
| OMNIC `.spa` | ano | ne | spektra Thermo Fisher OMNIC; údaje se čtou z hlavičky souboru |
| JCAMP-DX `.jdx`, `.dx` | ano | ne | například spektra z NIST WebBook |
| `.irproj` | ano | ano | formát projektu tohoto programu (JSON) |
| `.pdf` | ne | ano | report |
| `.csv` | ne | ano | píky, spektrum, nebo obojí |
| `.xlsx` | ne | ano | píky, spektrum a údaje |
| `.png`, `.svg` | ne | ano | spektrum jako obrázek |
| `.mol` | ano | ano | struktury v editoru molekul |
| `.sdf`, `.sd` | ano | ne | struktury v editoru molekul |

---

## Omezení a co je dobré vědět

- Návrhy programu (přiřazené vibrace, seřazené skupiny, souhrn, shody z knihovny) jsou
  pomůckou pro toho, kdo spektrum vyhodnocuje, nikoli náhradou jeho úsudku.
- Model funkčních skupin byl natrénován na spektrech kondenzované fáze a na spektrech
  v roztoku a jeho prahy byly nastaveny na spektrech kondenzované fáze. Spektra v plynné fázi
  byla vynechána, proto pro ně pořadí skupin není určeno.
- Čtečka `.spa` byla použita se spektry z přístrojů Nicolet iS5, iS10 a iS50. Nejde-li
  přečíst soubor z jiného přístroje, otevřete issue a soubor přiložte.
- Instalátor pro Windows i aplikace pro macOS nejsou podepsané, proto se objevují hlášení
  popsaná v části o instalaci.
- Automatická sestavení existují jen pro Windows a pro macOS s Apple Silicon.
- Hledání píků a korekce baseline pracují se spektrem tak, jak je. Neodstraňují
  atmosférický CO₂ ani vodní páru; k tomu slouží měření pozadí na přístroji.

---

## Řešení potíží

**„DLL load failed“ pro PySide6 ve Windows.** Nainstalujte
[Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe)
a program spusťte znovu.

**Soubor `.spa` nejde přečíst („unknown magic“).** Soubor pravděpodobně není standardní
spektrum OMNIC. Otevřete issue a soubor přiložte.

**Píky vycházejí převrácené, nebo se v transmitančním spektru nenajdou žádné.** Program
rozlišuje minima a maxima podle jednotky intenzity uložené v souboru. Pokud soubor uvádí
nesprávnou jednotku, uložte spektrum znovu se správnou.

**Program na Linuxu nestartuje.** Spusťte jej z terminálu a přečtěte si hlášení Qt.
Chybějící systémové knihovny jsou uvedeny v části o instalaci.

**Nastavení nebo knihovna vypadá poškozeně.** Zavřete program, přejmenujte složku
`.ir-spectra-analyzer` v domovském adresáři a spusťte jej znovu. Vaše projekty tím nejsou
dotčeny. Při hlášení problému uveďte, kterou verzi používáte (*Nápověda → O aplikaci*)
a co jste dělali těsně předtím.

---

## Pro vývojáře

### Struktura zdrojových kódů

```
ir-spectra-analyzer/
├── main.py                 # vstupní bod
├── app/                    # životní cyklus aplikace, konfigurace, služby knihovny a hromadných operací
├── core/                   # doménové modely: spektrum, pík, projekt, příkazy pro zpět
├── file_io/                # registr formátů, čtečky SPA a JCAMP, exportéry
├── processing/             # zpracování signálu, funkční skupiny, souhrnná analýza
├── matching/               # databáze referencí, hledání podobnosti, hodnocení kvality
├── chemistry/              # adaptéry RDKit, model editoru molekul, rozpoznávání struktur
├── reporting/              # sestavení PDF reportu a vykreslení spektra
├── ui/                     # rozhraní PySide6: hlavní okno, panely, dialogy, widgety
├── storage/                # databáze SQLite, nastavení, vestavěná knihovna vibrací, model skupin
├── tools/                  # skripty pro benchmark a trénink modelu funkčních skupin
├── scripts/                # pomocné skripty (generátor ikony)
├── packaging/              # specifikace PyInstalleru a skript Inno Setup
├── assets/                 # ikona aplikace
├── docs/screenshots/       # obrázky použité v tomto souboru
├── tests/                  # sada testů
└── IR_Spectral_Software_Architecture.md   # poznámky k návrhu
```

Několik pravidel, kterými se kód řídí:

1. Vrstva `ui/` nepracuje se soubory ani s numerikou, volá ostatní vrstvy.
2. `processing/` obsahuje čisté funkce: pole dovnitř, pole ven, žádný stav.
3. `core.project.Project` je jediným zdrojem pravdy o otevřeném pracovním prostoru.
4. Nové formáty souborů se přidávají registrací čtečky nebo zapisovače v
   `file_io.format_registry`, bez změn jinde.

`IR_Spectral_Software_Architecture.md` vysvětluje důvody podrobněji.

### Testy a kontroly

```bash
pip install -e ".[dev]"             # nástroje pro testy a vývoj

pytest -q                           # celá sada testů, běží bez displeje
ruff check . && ruff format --check .
mypy .                              # nebo: pre-commit run --all-files
```

Sada má asi 1 800 testů (pytest a pytest-qt). Samy si nastaví `QT_QPA_PLATFORM=offscreen`,
takže displej není potřeba, a složka `tests/fixtures/` obsahuje skutečná spektra OMNIC pro
testy od začátku do konce.

### Přispívání

Forkněte repozitář, vytvořte větev z `main`, ke každé změně chování přidejte test, spusťte
ruff, mypy a pytest a otevřete pull request. Zprávy commitů je vhodné psát v konvenčním stylu
(`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

### Sestavení instalátorů

Instalátory sestavuje workflow
[`.github/workflows/release.yml`](.github/workflows/release.yml). Nejdřív spustí statické
kontroly a testy, potom sestaví instalátor pro Windows a obraz disku pro macOS a oba připojí
k vydání na GitHubu. Spustit jej lze dvěma způsoby:

- odesláním značky ve tvaru `v<verze>`, například `git tag v1.2.3 && git push origin v1.2.3`
  (použijte verzi z `pyproject.toml`);
- nebo ručně (*Actions → Build release installers → Run workflow* na větvi `main`)
  se zaškrtnutou volbou **publish**. Sestaví verzi z `pyproject.toml` a na daném commitu
  vytvoří značku i vydání.

Číslo verze je uloženo v `pyproject.toml`, `app/config.py` a `packaging/installer.iss`.
`tests/test_security_packaging.py` porovnává první dva soubory s číslem, které očekává, takže
při zvýšení verze změňte i tam.

Sestavení na vlastním počítači:

```bash
# macOS
pip install -e ".[dev]" dmgbuild
python scripts/build_icon.py
IR_SPECTRA_VERSION=<verze> pyinstaller packaging/ir-spectra-analyzer-mac.spec --clean --noconfirm
dmgbuild -s packaging/dmg_settings.py -D version=<verze> -D arch=arm64 \
  "IR Spectra Analyzer" "dist/IR-Spectra-Analyzer-<verze>-arm64.dmg"
```

```powershell
# Windows (instalátor vyžaduje Inno Setup 6 z https://jrsoftware.org/)
pip install -e ".[dev]"
python scripts/build_icon.py
pyinstaller packaging\ir-spectra-analyzer.spec --clean --noconfirm
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging\installer.iss
```

Instalátor pro Windows skončí ve složce `dist\installer\`.

---

## Licence a poděkování

Program je vydán pod licencí MIT, viz [LICENSE](LICENSE). Lze jej volně používat, i komerčně.

OMNIC je registrovaná ochranná známka společnosti Thermo Fisher Scientific. Tento projekt čte
formát souborů `.spa`, ale s touto společností nemá žádné spojení. Program staví na knihovnách
RDKit, PyQtGraph, PySide6, SciPy, Matplotlib, ReportLab, openpyxl a SpectroChemPy a data
z NIST Chemistry WebBook byla použita pro model funkčních skupin a pro kontrolu knihovny
vibrací. Děkuji těm, kdo je udržují.
