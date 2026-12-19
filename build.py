import argparse

from blogkit.config import PROJECT_ROOT, SiteConfigError
from blogkit.content import ContentError
from blogkit.site import build_site


def main():
    parser = argparse.ArgumentParser(description="Build the site.")
    parser.add_argument("--drafts", action="store_true")
    args = parser.parse_args()
    try:
        build_site(PROJECT_ROOT, include_drafts=args.drafts)
    except (SiteConfigError, ContentError) as error:
        raise SystemExit(str(error))


if __name__ == "__main__":
    main()
