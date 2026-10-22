# print top-level YAML sections named upgrade* / deprecations* / removals / other
FNR==1 { insec=0 }
/^[A-Za-z_]+:/ { insec = ($0 ~ /^(upgrade|upgrade_[a-z]+|deprecations[a-z_]*|removals|other):/); if (insec) print "## " FILENAME ": " $0; next }
insec { print }
