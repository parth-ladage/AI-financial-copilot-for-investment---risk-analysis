#!/bin/sh
set -e

echo "Waiting for MySQL (up to 60s)..."
count=0
while [ $count -lt 60 ]; do
  python - <<PY
import socket,sys
try:
    s=socket.create_connection(("mysql",3306),2)
    s.close()
    print("MySQL reachable")
    sys.exit(0)
except Exception:
    sys.exit(1)
PY
  if [ $? -eq 0 ]; then
    break
  fi
  count=$((count+1))
  sleep 1
done

echo "Starting application"
exec uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
