#!/bin/bash
# Launch bCNC with proper DPI scaling for Sway 1.5x
export TK_SCALING=2.0
cd "$(dirname "$(readlink -f "$0")")"
exec mise exec -- uvx --from bCNC==1.0.4 bCNC "$@"
