"""Point the Evidence build at the GitHub Pages project path.

Local builds keep basePath empty. The workflow runs this script before
`npm run build` so the published site is served from /us-industry-macro.
"""

from pathlib import Path

CONFIG = Path("bi/evidence.config.yaml")
PLACEHOLDER = 'basePath: ""'
PAGES = "basePath: /us-industry-macro"


def main() -> None:
    text = CONFIG.read_text()
    if PLACEHOLDER not in text:
        raise SystemExit(
            "bi/evidence.config.yaml is missing the empty basePath placeholder."
        )
    CONFIG.write_text(text.replace(PLACEHOLDER, PAGES, 1))


if __name__ == "__main__":
    main()
