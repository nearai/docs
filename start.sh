#!/bin/sh
exec ./node_modules/.bin/mint dev --host --no-open --telemetry=false --port "${PORT:-3000}"
