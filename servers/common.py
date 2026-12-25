#servers/common.py - download helpers shared by every server type
import hashlib
import urllib.request

# PaperMC requires real contact info. Put your own URL or email here.
USER_AGENT = "mc-cli/0.1 (you@example.com)"


def open_url(url, agent=USER_AGENT):
    request = urllib.request.Request(url, headers={"User-Agent": agent})
    return urllib.request.urlopen(request, timeout=30)


def progress(label, percent):
    bar = "=" * (percent // 10)
    print(f"\r{label} [{bar:<10} {percent:3}%]", end="", flush=True)


def download(url, target, sha256=None, agent=USER_AGENT):
    """Download to a temporary file, check it, then rename it."""
    partial = target.with_name(target.name + ".part")
    digest = hashlib.sha256()
    done = 0
    with open_url(url, agent) as response, open(partial, "wb") as file:
        size = int(response.headers.get("Content-Length") or 0)
        while chunk := response.read(64 * 1024):
            file.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            if size:
                progress("Downloading installer", min(100, done * 100 // size))
    print()
    if (size and done != size) or (sha256 and digest.hexdigest() != sha256):
        partial.unlink()
        raise ValueError("the download is incomplete or corrupted")
    partial.replace(target)
