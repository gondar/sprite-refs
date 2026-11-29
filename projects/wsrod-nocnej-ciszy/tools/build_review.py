"""build_review.py: MusicGames docs/wsrod-nocnej-ciszy/anim-review/index.html (+ an artifact copy in OUT_ART) from the template and anim/manifest.json."""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MG = "/home/user/MusicGames"
man = json.load(open(MG + "/fingerpick-warmup/art/wsrod-nocnej-ciszy/anim/manifest.json"))
jobs = [json.loads(l) for l in open(os.path.join(HERE, "jobs.jsonl"))]
cost = sum(j.get("est_cost_usd") or 0 for j in jobs if j.get("state") == "ok")
PL = {
 "fox-sit": ("brzdąka dwa razy, lekko kiwa głową, koniec szalika i czubek ogona się kołyszą", "ta sama poza co fox.webp"),
 "fox-sing": ("śpiewa (pyszczek otwarty i półotwarty), kołysze głową, brzdąka", "ta sama poza co fox-sing.webp"),
 "fox-tiptoe": ("idzie na palcach, wysoko unosząc kolana, w miejscu (dwa kroki na pętlę); po ścieżce przesuwa go gra", "nowa poza: stoi na tylnych łapach"),
 "fox-stand": ("oddycha, mruga raz (klatka 6), raz delikatnie brzdąka", "nowa poza: stoi, stopy razem"),
 "dog-sit": ("macha ogonem dwa razy, mruga raz (klatka 6)", "ta sama poza co dog.webp"),
 "dog-bark": ("szczeka dwa razy (pysk otwarty w klatkach 2–3 i 6–7), przednie łapy lekko podskakują", "poza z dog.webp, oba uszy w górze"),
 "dog-sleep": ("powoli oddycha, czubek ogona drgnie", "nowa poza: leży, pysk na łapach"),
 "hen-idle": ("mruga, kiwa głową", "ta sama poza co hen.webp"),
 "duck-idle": ("mruga, kiwa głową", "ta sama poza co duck.webp"),
 "rabbit-idle": ("mruga, ucho lekko drga", "ta sama poza co rabbit.webp"),
 "dog-wake": ("budzi się: otwiera oczy, podnosi łeb, odpycha się przednimi łapami i siada (raz, nie w pętli; rozrzut wysokości i szew to tu sam ruch, nie błąd)", "jednorazowa, 14 komórek: pierwsza to klatka 1 śpiącego psa, trzy ostatnie to klatka 1 siedzącego (lekko niższa, lekko wyższa, w sam raz)"),
 "fox-stand-sing": ("śpiewa na stojąco: zamyka oczy, szeroko otwiera pyszczek, zamyka go w uśmiech, łeb lekko się kołysze, koniec szalika fruwa", "poza stojącego lisa (fox-stand), stopy na tej samej linii"),
 "fox-stand-bare": ("stoi z pustymi łapami złożonymi przy piersi, oddycha, mruga, koniec szalika i ogon lekko się kołyszą", "poza stojącego lisa bez ukulele (ukulele zostało na pniu)"),
 "fox-tiptoe-bare": ("skrada się na palcach z łapkami w górze, dwa kroki na pętlę; łapa na ziemi cofa się pod nim, a gra przesuwa go dokładnie o tyle, więc stopa stoi w miejscu", "bez ukulele, każda klatka stopami na linii śniegu"),
 "fox-stand-sing-bare": ("śpiewa na stojąco: zamyka oczy, otwiera pyszczek, rozkłada łapy i składa je z powrotem", "poza stojącego lisa bez ukulele"),
 "fox-fright": ("płoszy się: wytrzeszcza oczy, przysiada, podskakuje z sierścią dęba i ogonem jak szczotka, ląduje, uspokaja się", "jednorazowa, 12 klatek narysowanych (bez przenikania); pierwsza i ostatnia to klatka 1 stojącego lisa"),
 "fox-putdown": ("przestaje brzdąkać, zgarnia ogon i łapy, unosi ukulele, opuszcza je za gryf i stawia oparte o pień, puszcza, kładzie łapy na kolanach", "jednorazowa, 12 klatek narysowanych od pozy siedzącego lisa (fox-sit)"),
 "uke-on-stump": ("leży (nie rusza się)", "wycięte z ostatniej komórki odkładania: te same piksele, w tym samym miejscu"),
 "dog-lunge": ("przysiada, odbija się, leci z łapami do przodu, ląduje i siada ze szczeknięciem", "jednorazowa, 12 klatek narysowanych: pierwsza to klatka 1 siedzącego psa, ostatnia to klatka 1 szczekającego, przesunięta o długość skoku; tylne łapy stoją przy odbiciu, przednie przy lądowaniu; w grze odbity, w stronę lisa"),
 "fox-hop-bare": ("powoli wstaje na pniu (pochyla się, opiera łapy, podnosi biodra), przysiada, zeskakuje za pień i ląduje na palcach; gra przenosi go tylko w locie", "jednorazowa, 18 komórek: 12 klatek wstawania + 6 klatek skoku; pierwsza to siedzący lis bez ukulele, ostatnia to klatka 8 chodu"),
 "gil-idle": ("puszy się, przechyla główkę, ćwierka, mruga", "nowa postać: gil (ta sama technika co kura)"),
 "gil-fly": ("macha skrzydłami w miejscu; po niebie prowadzi go gra", "tułów na klatce 1 siedzącego gila"),
}
for k, (m, p) in PL.items():
    if k not in man["clips"]: continue   # round 3 dropped the standing strips with the ukulele
    man["clips"][k]["motion"], man["clips"][k]["pose"] = m, p
missing = {
 "Pozostałe stany": "pies: przechyla głowę, uszy, merdanie, opada, kładzie się, ziewa, śpiewa, obrót do lisa (papierowe odbicie z kodu); lis: stroi, zachwyt; kura wygląda z kurnika, kaczka idzie, królik uszy i serce, śpiew kury, kaczki, królika i gila. Zostają animacje najbliższe z ruchem z kodu.",
 "Po przeglądzie rundy 3": "komórki przenikania usunięte (odkładanie, płoszenie, skok psa narysowane od nowa po 12 klatek), skok z pnia to osobna animacja, tylna łapa w klatce 8 chodu poprawiona ręcznie, stopy na uderzeniu, ścieżka za pniem niżej. Drugi przegląd: wstawanie rozpisane na 12 klatek, lis skrada się wzdłuż płotu za pniem i za psem (pies leży trochę bliżej), staje na obu łapach i od razu stoi, pies skacze płynnie, szczeknięcie od początku, gil ląduje ze złożonymi skrzydłami.",
}
foot = (f"Zrobione narzędziem generate-game-gifs (gpt-image-2.6-flare, GIF przez APIYI, wysoka jakość, zatwierdzony rysunek jako wzór): "
        f"{len(man['clips'])} animacji z {sum(1 for j in jobs if j.get('state') == 'ok')} udanych zamówień (27 listopada: budzenie psa i śpiew lisa; 28 listopada, runda 3: lis bez ukulele – stoi, skrada się, śpiewa –, odkładanie ukulele (z drugiej próby), płoszenie, skok psa, gil siedzący i w locie; ukulele na pniu wycięte z odkładania), koszt szacunkowy ${cost:.2f}. Obwódka z papieru odtworzona w tej samej szerokości co na stillkach. "
        f"Paski WebP, manifest i wyniki kontroli: <code>fingerpick-warmup/art/wsrod-nocnej-ciszy/anim/</code>. Surowe GIF-y, prompty i dziennik zamówień: "
        f"<code>gondar/sprite-refs</code> → <code>projects/wsrod-nocnej-ciszy/</code>.")
data = {"clips": man["clips"], "states": man["states"], "missing": missing, "foot": foot}
tpl = open(os.path.join(HERE, "tools", "review_template.html")).read()
def page(art):
    return tpl.replace("__ART__", art).replace("__DATA__", json.dumps(data, ensure_ascii=False))
out = MG + "/docs/wsrod-nocnej-ciszy/anim-review/index.html"
os.makedirs(os.path.dirname(out), exist_ok=True)
head = '<!doctype html>\n<html lang="pl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
body = page("../../../fingerpick-warmup/art/wsrod-nocnej-ciszy/")
t_end = body.index("</style>") + len("</style>")
open(out, "w").write(head + body[:t_end] + "\n<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n</head>\n<body>\n" + body[t_end:] + "\n</body>\n</html>\n")
if len(sys.argv) > 1:
    open(sys.argv[1], "w").write(page("art/"))
print("wrote", out, "cost est", round(cost, 3))
