#!/bin/sh
# Preserve the old download URL without running the obsolete installer.
printf '%s\n' \
  'This Rosen installer has been retired. Do not run older copies.' \
  'No credentials are needed here. No services have been installed or started.' \
  'Use the manual setup at https://docs.ergoplatform.com/eco/rosen/ergo-watcher/' >&2
(exit 1)
