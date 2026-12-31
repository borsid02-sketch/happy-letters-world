#!/usr/bin/env python3
"""Normalize and import Happy Letters World MP3 files from the uploaded stage-6 ZIP."""
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "Android-Project/app/src/main/assets/audio"
BUNDLES = sorted(ROOT.glob("Happy_Letters_World_audio_integration_stage6*.zip"))
AR_LETTERS = {
    "alif.mp3", "baa.mp3", "taa.mp3", "thaa.mp3", "jeem.mp3", "haa.mp3",
    "khaa.mp3", "daal.mp3", "dhaal.mp3", "raa.mp3", "zay.mp3", "seen.mp3",
    "sheen.mp3", "saad.mp3", "daad.mp3", "taa2.mp3", "zaa.mp3", "ain.mp3",
    "ghain.mp3", "faa.mp3", "qaaf.mp3", "kaaf.mp3", "laam.mp3", "meem.mp3",
    "noon.mp3", "haa2.mp3", "waaw.mp3", "yaa.mp3",
}

def main():
    if not BUNDLES:
        raise SystemExit("Required audio bundle Happy_Letters_World_audio_integration_stage6*.zip is missing from repository root.")
    bundle = BUNDLES[-1]
    with zipfile.ZipFile(bundle) as archive:
        infos = [i for i in archive.infolist() if not i.is_dir() and i.filename.lower().endswith(".mp3")]
        siblings = {}
        for info in infos:
            name = info.filename.replace("\\", "/")
            if "/audio/" in name:
                siblings.setdefault(name.rsplit("/", 1)[0], []).append(Path(name).name)
        imported = set()
        for info in infos:
            name = info.filename.replace("\\", "/")
            if "/audio/" not in name or "/recordings_unmapped/" in name or "/source_recordings/" in name:
                continue
            filename = Path(name).name
            if "/audio/en/" in name:
                target = AUDIO / "en" / filename
            elif "/audio/fr/" in name:
                target = AUDIO / "fr" / filename
            elif "/audio/ar/letters/" in name and filename in AR_LETTERS:
                target = AUDIO / "ar/letters" / filename
            else:
                group = siblings.get(name.rsplit("/", 1)[0], [])
                if any(x.startswith("clip_") for x in group): category = "numbers"
                elif any(x.startswith("animal_") for x in group): category = "animals"
                elif any(x.startswith("color_part_") for x in group): category = "colors"
                elif any(x.startswith("encouragement_") for x in group): category = "encouragement"
                else: continue
                if filename.startswith("clip_"): target = AUDIO / "ar/numbers" / ("number_" + filename[len("clip_"):])
                elif filename.startswith("animal_"): target = AUDIO / "ar/animals" / filename
                elif filename.startswith("color_part_"): target = AUDIO / "ar/colors" / ("color_" + filename[len("color_part_"):])
                elif filename.startswith("encouragement_"): target = AUDIO / "ar/encouragement" / filename
                elif category == "animals" and filename == "original_full_recording.mp3": target = AUDIO / "ar/animals/animals_full.mp3"
                elif category == "encouragement" and filename == "original_full.mp3": target = AUDIO / "ar/encouragement/encouragement_full.mp3"
                elif category == "colors" and filename == "colors_full.mp3": target = AUDIO / "ar/colors/colors_full.mp3"
                elif category == "numbers": target = AUDIO / "ar/numbers/numbers_full.mp3"
                else: continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            imported.add(target)
    expected = [AUDIO / "ar/letters" / x for x in AR_LETTERS]
    for language in ("en", "fr"):
        expected.extend(AUDIO / language / f"{section}_full.mp3" for section in ("letters", "numbers", "animals", "colors", "encouragement"))
    for section in ("numbers", "animals", "colors", "encouragement"):
        expected.append(AUDIO / "ar" / section / f"{section}_full.mp3")
    missing = [str(p.relative_to(ROOT)) for p in expected if not p.exists() or p.stat().st_size < 512]
    if missing: raise SystemExit("Missing or empty audio files:\n" + "\n".join(missing))
    all_mp3 = list(AUDIO.rglob("*.mp3"))
    if len(all_mp3) != 131: raise SystemExit(f"Expected 131 normalized MP3 assets, found {len(all_mp3)}")
    for file in all_mp3:
        header = file.read_bytes()[:4]
        valid = header[:3] == b"ID3" or (len(header) >= 2 and header[0] == 0xFF and (header[1] & 0xE0) == 0xE0)
        if file.stat().st_size < 512 or not valid: raise SystemExit(f"Invalid MP3 signature: {file}")
    print(f"Audio import successful: {len(imported)} files copied; {len(all_mp3)} normalized MP3 assets validated.")

if __name__ == "__main__":
    main()
