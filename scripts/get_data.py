"""Download the six Instacart CSV files into data/ (about 200 MB to download, 715 MB on disk).

Usage (from the repository root):
    python scripts/get_data.py                 # download from Kaggle: public dataset, no account, no key
    python scripts/get_data.py --from PATH     # use files downloaded by hand: a .zip, or a folder with the CSV files
    python scripts/get_data.py --check         # only check the files already in data/

Source: https://www.kaggle.com/datasets/psparks/instacart-market-basket-analysis
"""
import argparse
import os
import shutil
import ssl
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = "https://www.kaggle.com/datasets/psparks/instacart-market-basket-analysis"
URL = os.environ.get("SB_DATA_URL", "https://www.kaggle.com/api/v1/datasets/download/psparks/instacart-market-basket-analysis")
FILES = {  # name: (exact size in bytes, start of the first line)
    "departments.csv": (270, "department_id,department"),
    "aisles.csv": (2_603, "aisle_id,aisle"),
    "products.csv": (2_166_953, "product_id,product_name,aisle_id,department_id"),
    "order_products__train.csv": (24_680_147, "order_id,product_id,"),
    "orders.csv": (108_968_645, "order_id,user_id,"),
    "order_products__prior.csv": (577_550_706, "order_id,product_id,"),
}


def problem(path, size, header):
    """None if the file is the expected one, else a short reason."""
    if not path.is_file():
        return "missing"
    if path.stat().st_size != size:
        return f"{path.stat().st_size:,} bytes instead of {size:,}"
    with path.open(encoding="utf-8") as f:
        if not f.readline().startswith(header):
            return "unexpected first line"
    return None


def problems(folder):
    return {name: why for name, (size, header) in FILES.items() if (why := problem(folder / name, size, header))}


def unpack(archive, folder):
    """Copy the six CSV files out of a zip, wherever they are inside it."""
    with zipfile.ZipFile(archive) as z:
        for member in z.infolist():
            name = Path(member.filename).name
            if name in FILES and not member.filename.startswith("__MACOSX"):
                part = folder / (name + ".part")
                with z.open(member) as source, part.open("wb") as target:
                    shutil.copyfileobj(source, target, 1 << 20)
                part.replace(folder / name)


def certificates():
    """System certificates, plus certifi's: Python from python.org on macOS has none of its own."""
    context = ssl.create_default_context()
    try:
        import certifi
        context.load_verify_locations(certifi.where())
    except ImportError:
        pass
    return context


def download(target):
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (SmartBasket get_data.py)"})
    started = last = time.time()
    done = 0
    with urllib.request.urlopen(request, timeout=60, context=certificates()) as response, target.open("wb") as out:
        size = int(response.headers.get("Content-Length") or 0)
        while chunk := response.read(1 << 20):
            out.write(chunk)
            done += len(chunk)
            if time.time() - last > 5:
                last = time.time()
                print(f"  {done / 1e6:,.0f} MB" + (f" / {size / 1e6:,.0f} MB" if size else ""), flush=True)
    if size and done != size:
        raise RuntimeError(f"incomplete download ({done:,} of {size:,} bytes)")
    if not zipfile.is_zipfile(target):
        raise RuntimeError("the answer is not a zip file")
    print(f"  downloaded {done / 1e6:,.0f} MB in {time.time() - started:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="source", metavar="PATH", help="a .zip or a folder downloaded by hand")
    parser.add_argument("--check", action="store_true", help="only check the files already in data/")
    parser.add_argument("--dir", default=str(ROOT / "data"), help="destination folder (default: data/)")
    args = parser.parse_args()
    folder = Path(args.dir)
    folder.mkdir(parents=True, exist_ok=True)

    if args.source:
        source = Path(args.source).expanduser()
        if source.is_dir():
            for archive in sorted(source.glob("*.zip")):      # Google Drive can split a folder into several zips
                unpack(archive, folder)
            for name in FILES:
                found = next(iter(sorted(source.rglob(name))), None)
                if found and found.resolve() != (folder / name).resolve():
                    shutil.copyfile(found, folder / name)
        elif source.is_file() and zipfile.is_zipfile(source):
            unpack(source, folder)
        else:
            sys.exit(f"{source} is neither a zip file nor a folder")
    elif not args.check and problems(folder):
        archive = folder / "instacart.zip.part"
        for attempt in range(1, 4):
            print(f"Downloading from Kaggle (attempt {attempt}/3) ...", flush=True)
            try:
                download(archive)
                print("  unpacking ...", flush=True)
                unpack(archive, folder)
                break
            except Exception as error:
                print(f"  failed: {type(error).__name__}: {error}", flush=True)
                if attempt < 3:
                    time.sleep(5 * attempt)
        archive.unlink(missing_ok=True)

    bad = problems(folder)
    for name in FILES:
        print(f"{'OK     ' if name not in bad else 'PROBLEM'} {name}" + (f": {bad[name]}" if name in bad else ""))
    if bad:
        sys.exit(f"\nSome files are not ready in {folder}. Run this command again, or download the dataset by hand:\n"
                 f"  1. {PAGE} (button Download)\n"
                 "  2. python scripts/get_data.py --from path/to/the/downloaded.zip   (or the folder with the CSV files)")
    print(f"\nDATA READY in {folder}")


if __name__ == "__main__":
    main()
