from PIL import ImageDraw, ImageFont

PISAVA = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def dodaj_napis(slika, besedilo, zgornji):
    besede = besedilo.upper().split()
    if not besede:
        return
    risba = ImageDraw.Draw(slika)
    sirina, visina = slika.size
    rob = max(3, round(min(slika.size) * 0.035))
    prostor = sirina - 2 * rob
    zacetna_velikost = max(12, min(sirina // 10, visina // 8))

    # Zmanjšuj pisavo, dokler cel napis ne gre v zgornjo ali spodnjo tretjino.
    for velikost in range(zacetna_velikost, 7, -1):
        pisava = ImageFont.truetype(PISAVA, velikost)
        obroba = max(1, velikost // 20)
        vrstice = [besede[0]]
        for beseda in besede[1:]:
            skupaj = vrstice[-1] + " " + beseda
            if risba.textlength(skupaj, font=pisava) + 2 * obroba <= prostor:
                vrstice[-1] = skupaj
            else:
                vrstice.append(beseda)
        napis = "\n".join(vrstice)
        slog = dict(font=pisava, align="center", spacing=max(2, velikost // 12),
                    stroke_width=obroba)
        levo, vrh, desno, dno = risba.multiline_textbbox((0, 0), napis, **slog)
        if desno - levo <= prostor and dno - vrh <= visina // 3:
            x = (sirina - (desno - levo)) // 2 - levo
            y = rob - vrh if zgornji else visina - rob - dno
            risba.multiline_text((x, y), napis, fill="white", stroke_fill="black", **slog)
            return
    raise ValueError("Napis je predolg za izbrano sliko. Skrajšaj ga ali izberi večjo sliko.")
