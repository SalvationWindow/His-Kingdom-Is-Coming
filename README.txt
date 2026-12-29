HIS KINGDOM IS COMING — NEWS WATCH

Create a separate PUBLIC GitHub repository called His-Kingdom-Is-Coming under SalvationWindow.
Upload index.html, news.json, sources.json and fetch_news.py to the repository ROOT.
Upload .github/workflows/update-news.yml with its complete path.
In Settings > Pages choose Deploy from a branch, branch main, folder /(root), Save.
Use the GitHub Pages URL shown there; do not add a custom domain.
In Actions select Update News Watch > Run workflow on main.
If commit fails due to permissions, check Settings > Actions > General > Workflow permissions.

After verifying the site, add this menu link to SalvationWindowClosing's main HTML navigation:
<a href="https://salvationwindow.github.io/His-Kingdom-Is-Coming/" target="_blank" rel="noopener noreferrer">News Watch</a>
Confirm the actual Pages URL in Settings > Pages before adding this link.

Cautions: RSS feeds may change or block requests; some categories may have no stories.
The All Israel News feed uses a Google News site search, not an official publisher RSS feed.
This code uses headline keyword classification, not fact-checking or prophetic interpretation.
Scheduled GitHub Actions may be delayed or disabled after repository inactivity.
No live feed retrieval was performed during package creation.
