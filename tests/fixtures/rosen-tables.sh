docker compose exec -T db sh -ec \
  'exec psql -X -v ON_ERROR_STOP=1 -U "${POSTGRES_USER:?}" -d "${POSTGRES_DB:?}" -c "\dt"'
