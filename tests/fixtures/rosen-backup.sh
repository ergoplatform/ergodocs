(
  set -eu
  umask 077
  dest=$(mktemp -d "$HOME/rosen-db.XXXXXXXX") || exit 1
  docker compose exec -T db sh -ec \
    'exec pg_dump -Fc -U "${POSTGRES_USER:?}" -d "${POSTGRES_DB:?}"' \
    > "$dest/database.partial" || exit 1
  docker compose exec -T db pg_restore --exit-on-error --file=/dev/null \
    < "$dest/database.partial" || exit 1
  mv "$dest/database.partial" "$dest/database.dump" || exit 1
  printf 'Archive: %s\n' "$dest/database.dump"
)
