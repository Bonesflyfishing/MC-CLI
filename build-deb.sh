#!/bin/sh
# Builds mc-cli_<version>_all.deb from the project folder
set -e
cd "$(dirname "$0")"
VERSION="${1:-1.0}"
STAGE="$(mktemp -d)"   # build outside /mnt/c, which has the wrong permissions
APP="$STAGE/usr/lib/mc-cli"

mkdir -p "$STAGE/DEBIAN" "$APP" "$STAGE/usr/bin"
cp -r mc.py registry.py commands servers "$APP/"
find "$APP" -name __pycache__ -prune -exec rm -rf {} +
find "$APP" -name '*.py' -exec sed -i 's/\r$//' {} +
ln -s ../lib/mc-cli/mc.py "$STAGE/usr/bin/mc"

cat > "$STAGE/DEBIAN/control" <<EOF
Package: mc-cli
Version: $VERSION
Architecture: all
Maintainer: mc-cli maintainer
Depends: python3, tmux, micro, ca-certificates, libcurl4, openjdk-25-jre-headless
Conflicts: mc
Description: Install and manage Minecraft servers from the command line
EOF

# remove Python's cache files on uninstall
cat > "$STAGE/DEBIAN/prerm" <<'EOF'
#!/bin/sh
find /usr/lib/mc-cli -name __pycache__ -prune -exec rm -rf {} +
EOF

chmod -R u=rwX,go=rX "$STAGE"
chmod 755 "$APP/mc.py" "$STAGE/DEBIAN/prerm"
dpkg-deb --root-owner-group --build "$STAGE" "mc-cli_${VERSION}_all.deb"
rm -rf "$STAGE"
