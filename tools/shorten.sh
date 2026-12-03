#!/bin/sh
# Pravi kratke linkove (is.gd i v.gd) za stranicu. Rezultat u tools/shorten_result.txt
URL="https://kaspublic.github.io/gradski-prevoz-nk/"
: > tools/shorten_result.txt
for svc in is.gd v.gd; do
  for name in prevoznk prevoz-nk gradskiprevoznk; do
    r=$(curl -s --get "https://$svc/create.php" --data-urlencode "format=simple" --data-urlencode "url=$URL" --data-urlencode "shorturl=$name")
    echo "$svc $name -> $r" >> tools/shorten_result.txt
    case "$r" in https://*) break;; esac
  done
done
cat tools/shorten_result.txt
