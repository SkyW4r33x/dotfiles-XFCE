#!/bin/sh

interface=$(ip tuntap show | awk -F: 'NR == 1 { print $1 }')
ip=
if [ -n "$interface" ]; then
    ip=$(ip -o -4 addr show dev "$interface" scope global |
        awk 'NR == 1 { sub(/\/.*/, "", $4); print $4 }')
fi

printf '<icon>draw-cuboid</icon>'
if [ -z "$ip" ]; then
    printf '<txt>Desconectado</txt>'
elif command -v xclip >/dev/null 2>&1; then
    printf '<txt>%s</txt>' "$ip"
    printf "<txtclick>sh -c 'printf %%s %s | xclip -selection clipboard'</txtclick>" "$ip"
    printf '<tool>VPN IP (click to copy)</tool>'
else
    printf '<txt>%s</txt><tool>VPN IP (install xclip to copy)</tool>' "$ip"
fi
