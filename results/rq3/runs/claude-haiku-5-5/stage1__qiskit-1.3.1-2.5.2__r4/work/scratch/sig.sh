#!/bin/bash
# usage: sig.sh TAG FILE LINE [N]  -- print N lines from LINE of FILE at TAG
git show "$1:$2" | sed -n "$3,$(( $3 + ${4:-25} ))p"
