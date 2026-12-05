#!/bin/sh

interface=$(ip -4 route show default | awk '
    {
        for (i = 1; i < NF; i++)
            if ($i == "dev") { print $(i+1); exit }
    }')
ip=
if [ -n "$interface" ]; then
    ip=$(ip -o -4 addr show dev "$interface" scope global |
        awk 'NR == 1 { sub(/\/.*/, "", $4); print $4 }')
fi

printf '<icon>network-wired-symbolic</icon>'
if [ -z "$ip" ]; then
    printf '<txt>Sin IP local</txt>'
elif command -v xclip >/dev/null 2>&1; then
    printf '<txt>%s</txt>' "$ip"
    printf "<txtclick>sh -c 'printf %%s %s | xclip -selection clipboard'</txtclick>" "$ip"
    printf '<tool>IP local (click to copy)</tool>'
else
    printf '<txt>%s</txt><tool>IP local (install xclip to copy)</tool>' "$ip"
fi
