# Daily English News Reader

A child-friendly English news reader website. GitHub Pages deployment is configured through GitHub Actions.

## Publishing

Enable GitHub Pages in repository Settings → Pages, selecting GitHub Actions as the build and deployment source. The workflow in `.github/workflows/` will deploy the static site.

Search indexing is discouraged using a robots meta directive and robots.txt. This is not access control.
