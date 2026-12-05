#!/bin/bash

target_file="$HOME/.config/bin/target/target.txt"
printf '<icon>mark-location</icon>'

if [[ ! -r "$target_file" ]] ||
   ! read -r ip_address machine_name < "$target_file" ||
   [[ ! "$ip_address" =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}$ || -z "$machine_name" ]]; then
    printf '<txt>Sin Objetivo</txt>'
    exit 0
fi

label=$(printf '%s - %s' "$ip_address" "$machine_name" |
    sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')
printf '<txt>%s</txt>' "$label"
if command -v xclip >/dev/null 2>&1; then
    printf "<txtclick>sh -c 'printf %%s %s | xclip -selection clipboard'</txtclick>" "$ip_address"
    printf '<tool>Target IP (click to copy)</tool>'
else
    printf '<tool>Target IP (install xclip to copy)</tool>'
fi
