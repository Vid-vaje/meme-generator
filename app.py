import base64
import os
import socket
from io import BytesIO

from flask import Flask, render_template, request
from PIL import Image, ImageOps, UnidentifiedImageError

from napis import dodaj_napis

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def stran(**podatki):
    kontejner = socket.gethostname() if os.getenv("MEME_RUNTIME") == "docker" else None
    return render_template("index.html", kontejner=kontejner, **podatki)


@app.errorhandler(413)
def prevelika_zahteva(_):
    return stran(napaka="Nalaganje je preveliko. Izberi manjšo sliko (do 9 MB)."), 413


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return stran()

    datoteka = request.files.get("slika")
    zgoraj = request.form.get("zgoraj", "").strip()
    spodaj = request.form.get("spodaj", "").strip()
    try:
        if not datoteka or not datoteka.filename:
            raise ValueError("Izberi sliko.")
        if not (zgoraj or spodaj):
            raise ValueError("Vnesi vsaj en napis.")
        if max(len(zgoraj), len(spodaj)) > 100:
            raise ValueError("Vsak napis lahko vsebuje največ 100 znakov.")

        with Image.open(datoteka.stream, formats=["PNG", "JPEG", "WEBP"]) as izvor:
            if izvor.width * izvor.height > 20_000_000:
                raise ValueError("Slika je prevelika. Izberi sliko z največ 20 milijoni pik.")
            slika = ImageOps.exif_transpose(izvor).convert("RGBA")
        slika.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
        ozadje = Image.new("RGB", slika.size, "white")
        ozadje.paste(slika, mask=slika.getchannel("A"))
        dodaj_napis(ozadje, zgoraj, zgornji=True)
        dodaj_napis(ozadje, spodaj, zgornji=False)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        return stran(napaka="Slike ni mogoče prebrati. Izberi veljavno sliko JPG, PNG ali WebP.",
                     zgoraj=zgoraj, spodaj=spodaj), 400
    except ValueError as napaka:
        return stran(napaka=str(napaka), zgoraj=zgoraj, spodaj=spodaj), 400

    izhod = BytesIO()
    ozadje.save(izhod, format="JPEG", quality=90)
    meme = base64.b64encode(izhod.getvalue()).decode("ascii")
    return stran(meme=meme, zgoraj=zgoraj, spodaj=spodaj)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
