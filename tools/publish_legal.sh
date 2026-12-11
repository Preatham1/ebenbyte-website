#!/bin/zsh
# Publishes the FINAL SpendMap Privacy Policy and Terms on this site (run only after the founder approves the text).
#   zsh tools/publish_legal.sh "11 December 2026"
# 1. Writes the publication date into the project's legal files (the app bundles the same files: rebuild the app after).
# 2. Builds spendmap/privacy/ and spendmap/terms/ WITHOUT the draft banner / noindex.
# 3. Adds both pages to sitemap.xml.
# Then: review locally (python3 -m http.server 8102 --bind 127.0.0.1), commit, and deploy (see README "Deploy").
set -e
DATE="$1"; [ -z "$DATE" ] && { echo 'Usage: zsh tools/publish_legal.sh "11 December 2026"'; exit 1; }
LEGAL="$HOME/Desktop/MoneyAgentAndroid/legal"
for f in PRIVACY_POLICY.md TERMS_AND_CONDITIONS.md; do
  grep -q "\[PUBLICATION DATE\]" "$LEGAL/$f" && sed -i '' "s/\[PUBLICATION DATE\]/$DATE/" "$LEGAL/$f"
  if grep -q "\[" <(grep -v "^<!--\|^     " "$LEGAL/$f"); then echo "Unfilled [ ] left in $f; stopping."; exit 1; fi
done
python3 tools/build_legal.py "$LEGAL/PRIVACY_POLICY.md" spendmap/privacy/index.html "Privacy Policy"
python3 tools/build_legal.py "$LEGAL/TERMS_AND_CONDITIONS.md" spendmap/terms/index.html "Terms & Conditions"
grep -q "spendmap/privacy/" sitemap.xml || sed -i '' 's#  <url><loc>https://ebenbyte.pages.dev/support/</loc></url>#  <url><loc>https://ebenbyte.pages.dev/support/</loc></url>\n  <url><loc>https://ebenbyte.pages.dev/spendmap/privacy/</loc></url>\n  <url><loc>https://ebenbyte.pages.dev/spendmap/terms/</loc></url>#' sitemap.xml
echo "Done. Effective date: $DATE. Next: preview, commit here and in MoneyAgentAndroid, rebuild the app, deploy."
