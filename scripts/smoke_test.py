import sys
import urllib.request


def check(url: str) -> None:
    with urllib.request.urlopen(url, timeout=5) as response:
        if response.status != 200:
            raise SystemExit(f"{url} returned {response.status}")


if __name__ == "__main__":
    base_url = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8000"
    for path in ["/health", "/ready", "/metrics"]:
        check(base_url + path)
    print("smoke tests passed")
