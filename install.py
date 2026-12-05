#!/usr/bin/python3
# -*- coding: utf-8 -*-
#
# Author: Jordan aka SkyW4r33x
# Description: XFCE dotfiles installer with panel plugins
# Version: 1.3.4

import os
import json
import subprocess
import tarfile
import zipfile
import tempfile
import sys
import shutil
import shlex
import time
from pathlib import Path
import logging
import re
import pwd
import platform
from uuid import uuid4

# ------------------------------- Kali Style Class --------------------------- #

class KaliStyle:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    BLUE = '\033[38;2;39;127;255m'
    TURQUOISE = '\033[38;2;71;212;185m'
    ORANGE = '\033[38;2;255;138;24m'
    WHITE = '\033[37m'
    GREY = '\033[38;5;242m'
    RED = '\033[38;2;220;20;60m'
    GREEN = '\033[38;2;71;212;185m'
    YELLOW = '\033[0;33m'
    MAGENTA = '\033[0;35m'
    CYAN = '\033[0;36m'
    SUDO_COLOR = '\033[38;2;94;189;171m'
    APT_COLOR = '\033[38;2;73;174;230m'
    SUCCESS = f"   {TURQUOISE}{BOLD}✔{RESET}"
    ERROR = f"   {RED}{BOLD}✘{RESET}"
    INFO = f"{BLUE}{BOLD}[i]{RESET}"
    WARNING = f"{YELLOW}{BOLD}[!]{RESET}"

# ------------------------------- Combined Installer Class --------------------------- #

class CombinedInstaller:

    def __init__(self):
        if os.getuid() == 0:
            print(f"{KaliStyle.ERROR} Do not run this script with sudo or as root. Use a normal user.")
            sys.exit(1)
        
        user = pwd.getpwuid(os.getuid())
        self.home_dir = user.pw_dir
        self.current_user = user.pw_name
        self.config_dir = os.path.join(self.home_dir, '.config')
        self.script_dir = os.path.dirname(os.path.realpath(__file__))
        self.pictures_dir = os.path.join(self.home_dir, 'Pictures')
        self.actions_taken = []
        if shutil.which('xdg-user-dir'):
            success, output = self.run_command(['xdg-user-dir', 'PICTURES'])
            if success and output.strip():
                self.pictures_dir = output.strip()

        log_path = os.path.join(self.script_dir, 'install.log')
        logging.basicConfig(filename=log_path, level=logging.INFO, 
                            format='%(asctime)s - %(levelname)s - %(message)s')

    def show_banner(self):
        print(f"{KaliStyle.BLUE}{KaliStyle.BOLD}")
        print("""
██████╗  ██████╗ ████████╗███████╗██╗██╗     ███████╗███████╗
██╔══██╗██╔═══██╗╚══██╔══╝██╔════╝██║██║     ██╔════╝██╔════╝
██║  ██║██║   ██║   ██║   █████╗  ██║██║     █████╗  ███████╗
██║  ██║██║   ██║   ██║   ██╔══╝  ██║██║     ██╔══╝  ╚════██║
██████╔╝╚██████╔╝   ██║   ██║     ██║███████╗███████╗███████║
╚═════╝  ╚═════╝    ╚═╝   ╚═╝     ╚═╝╚══════╝╚══════╝╚══════╝                                     
                ██╗  ██╗███████╗ ██████╗███████╗             
                ╚██╗██╔╝██╔════╝██╔════╝██╔════╝             
                 ╚███╔╝ █████╗  ██║     █████╗               
                 ██╔██╗ ██╔══╝  ██║     ██╔══╝               
                ██╔╝ ██╗██║     ╚██████╗███████╗             
                ╚═╝  ╚═╝╚═╝      ╚═════╝╚══════╝             
              """)
        print(f"{KaliStyle.WHITE}\t\t [ Dotfiles XFCE - v.1.3.4 ]{KaliStyle.RESET}")
        print(f"{KaliStyle.GREY}\t\t  [ Created by SkyW4r33x ]{KaliStyle.RESET}\n")

    def run_command(self, command, sudo=False, quiet=True, timeout=60):
        if sudo:
            command = ['sudo', '-n', *command]
        try:
            result = subprocess.run(
                command,
                check=True,
                stdout=subprocess.PIPE if quiet else None,
                stderr=subprocess.PIPE if quiet else None,
                text=True,
                timeout=timeout,
            )
            return True, result.stdout if quiet else ""
        except subprocess.CalledProcessError as e:
            if not quiet:
                print(f"{KaliStyle.ERROR} Error executing command: {command}")
                print(f"Output: {e.stdout}")
                print(f"Error: {e.stderr}")
            logging.error(f"Error executing command: {command} - {e}\nOutput: {e.stdout}\nError: {e.stderr}")
            return False, ""
        except subprocess.TimeoutExpired:
            print(f"{KaliStyle.ERROR} Command timeout: {command}")
            logging.error(f"Command timeout: {command}")
            return False, ""
        except OSError as e:
            print(f"{KaliStyle.ERROR} Could not execute {command[0]}: {e}")
            return False, ""

    def check_os(self):
        if not os.path.exists('/etc/debian_version'):
            print(f"{KaliStyle.ERROR} This script is designed for Debian/Kali based systems")
            return False
        return True

    def check_sudo_privileges(self):
        success, _ = self.run_command(['sudo', '-v'], quiet=False)
        return success

    def check_required_files(self):
        required_files = [
            "bin", "JetBrainsMono.zip", "extractPorts.py", ".zshrc", 
            "terminator", "kitty", "sudo-plugin", 
            "wallpaper/kali-simple-3840x2160.png", 
            "wallpaper/browser-home-page-banner.jpg",
            "logo-menu.png", "nvim-x86_64.tar.gz",
        ]
        missing = [f for f in required_files if not os.path.exists(os.path.join(self.script_dir, f))]
        if missing:
            print(f"{KaliStyle.ERROR} Missing required files: {', '.join(missing)}")
            print(f"{KaliStyle.INFO} Make sure they are in {self.script_dir}")
            return False
        return True

    def check_xfce_environment(self):
        desktop_env = os.environ.get('XDG_CURRENT_DESKTOP', '').lower()
        session_type = os.environ.get('XDG_SESSION_DESKTOP', '').lower()
        if "xfce" not in desktop_env and "xfce" not in session_type:
            print(f"{KaliStyle.WARNING} This script is designed for XFCE environments.")
            print(f"{KaliStyle.INFO} Current desktop: {desktop_env or 'unknown'}")
            response = input(f"{KaliStyle.WARNING} Continue anyway? [y/N]: ").lower()
            if response != 'y':
                return False
        if not all(shutil.which(command) for command in ('xfconf-query', 'xfdesktop', 'xfce4-panel')):
            print(f"{KaliStyle.ERROR} Install XFCE, xfconf and xfce4-panel before running this installer.")
            return False
        success, _ = self.run_command(['xfconf-query', '-l'])
        if not success:
            print(f"{KaliStyle.ERROR} Could not connect to XFCE settings. Run from your XFCE session.")
        return success

    def install_additional_packages(self):
        print(f"\n{KaliStyle.INFO} Installing tools")
        self.packages = [
            'xclip', 'zsh', 'lsd', 'bat', 'terminator', 'kitty',
            'keepassxc', 'flameshot', 'jp2a', 'nautilus', 'fzf', 'iproute2',
            'xfce4-genmon-plugin', 'fonts-cantarell', 'python3-colorama', 'libglib2.0-bin',
        ]
        self.max_length = max(len(pkg) for pkg in self.packages)
        self.state_length = 20
        self.states = {pkg: f"{KaliStyle.GREY}Pending{KaliStyle.RESET}" for pkg in self.packages}
        
        def print_status(first_run=False):
            if not first_run:
                print(f"\033[{len(self.packages) + 1}A", end="")
            print(f"{KaliStyle.INFO} Installing packages:")
            for pkg, state in self.states.items():
                print(f"\033[K", end="")
                print(f"  {KaliStyle.YELLOW}•{KaliStyle.RESET} {pkg:<{self.max_length}} {state}")
            sys.stdout.flush()

        try:
            print(f"{KaliStyle.INFO} Updating repositories...")
            success, _ = self.run_command(['apt', 'update'], sudo=True, quiet=True, timeout=300)
            if not success:
                print(f"{KaliStyle.ERROR} Error updating repositories")
                return False
            print(f"{KaliStyle.SUCCESS} Repositories updated")

            print_status(first_run=True)
            failed_packages = []
            for pkg in self.packages:
                _, status = self.run_command(['dpkg-query', '-W', '-f=${db:Status-Status}', pkg])
                if status == 'installed':
                    self.states[pkg] = f"{KaliStyle.GREEN}Already installed{KaliStyle.RESET}"
                    print_status()
                    continue
                
                self.states[pkg] = f"{KaliStyle.YELLOW}Installing...{KaliStyle.RESET}"
                print_status()
                success, _ = self.run_command(['apt', 'install', '-y', pkg], sudo=True, quiet=True, timeout=300)
                if success:
                    self.states[pkg] = f"{KaliStyle.GREEN}Completed{KaliStyle.RESET}"
                    self.actions_taken.append({'type': 'package', 'pkg': pkg})
                else:
                    self.states[pkg] = f"{KaliStyle.RED}Failed{KaliStyle.RESET}"
                    failed_packages.append(pkg)
                    print(f"{KaliStyle.WARNING} Warning: Failed to install {pkg}, continuing...")
                print_status()
                time.sleep(0.2)
            
            if failed_packages:
                print(f"\n{KaliStyle.WARNING} The following packages failed: {', '.join(failed_packages)}")
                print(f"{KaliStyle.INFO} Check install.log for more details.")
                return False
            print(f"\n{KaliStyle.SUCCESS} Installation completed")
            return True
        except Exception as e:
            print(f"\n{KaliStyle.ERROR} Error installing packages: {str(e)}")
            logging.error(f"General error in install_additional_packages: {str(e)}")
            return False

    def backup_local_path(self, path):
        if os.path.lexists(path):
            backup = f"{path}.backup.{uuid4().hex}"
            os.rename(path, backup)
            self.actions_taken.append({'type': 'backup', 'original': path, 'backup': backup})
            print(f"{KaliStyle.INFO} Backup created at {backup}")

    def copy_local_file(self, source, dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with tempfile.TemporaryDirectory(dir=os.path.dirname(dest)) as staging:
            staged_file = os.path.join(staging, 'file')
            shutil.copy2(source, staged_file)
            self.backup_local_path(dest)
            self.actions_taken.append({'type': 'file_copy', 'dest': dest})
            os.replace(staged_file, dest)

    def copy_files(self):
        print(f"\n{KaliStyle.INFO} Copying files...")
        source_bin = os.path.join(self.script_dir, "bin")
        dest_bin = os.path.join(self.config_dir, 'bin')
        os.makedirs(self.config_dir, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=self.config_dir) as staging:
            staged_bin = os.path.join(staging, 'bin')
            shutil.copytree(source_bin, staged_bin)
            # Keep the current target, including an intentionally cleared target.
            old_target_dir = os.path.join(dest_bin, 'target')
            if os.path.isdir(old_target_dir):
                old_target = os.path.join(old_target_dir, 'target.txt')
                staged_target = os.path.join(staged_bin, 'target', 'target.txt')
                if os.path.isfile(old_target):
                    shutil.copy2(old_target, staged_target)
                else:
                    os.unlink(staged_target)
            self.backup_local_path(dest_bin)
            self.actions_taken.append({'type': 'dir_copy', 'dest': dest_bin})
            os.rename(staged_bin, dest_bin)
        print(f"{KaliStyle.SUCCESS} Files copied")
        return True

    def set_permissions(self):
        print(f"\n{KaliStyle.INFO} Setting permissions...")
        scripts = [
            os.path.join(self.home_dir, '.config/bin/target.sh'),
            os.path.join(self.home_dir, '.config/bin/ethernet.sh'),
            os.path.join(self.home_dir, '.config/bin/vpnip.sh')
        ]
        
        for script in scripts:
            if not os.path.exists(script):
                print(f"{KaliStyle.WARNING} Script not found: {os.path.basename(script)}")
                continue
            try:
                os.chmod(script, 0o755)
                print(f"{KaliStyle.SUCCESS} Permissions set for {os.path.basename(script)}")
            except Exception as e:
                print(f"{KaliStyle.ERROR} Error setting permissions for {script}: {str(e)}")
                logging.error(f"Error setting permissions: {str(e)}")
                return False
        return True

    def add_settarget_function(self):
        print(f"\n{KaliStyle.INFO} Adding settarget function...")
        shell = os.environ.get('SHELL', '').split('/')[-1]
        
        if shell == 'zsh':
            rc_file = '.zshrc'
        elif shell == 'bash':
            rc_file = '.bashrc'
        else:
            print(f"{KaliStyle.WARNING} Shell '{shell}' not supported (only Bash/Zsh). Trying .bashrc...")
            rc_file = '.bashrc'

        rc_path = os.path.join(self.home_dir, rc_file)
        
        if not os.path.exists(rc_path):
            try:
                Path(rc_path).touch()
                print(f"{KaliStyle.INFO} Created {rc_file}")
            except Exception as e:
                print(f"{KaliStyle.ERROR} Could not create {rc_file}: {str(e)}")
                return False

        function_text = f"""
    # ------------------------------- settarget Function --------------------------- #
    function settarget() {{

        local WHITE='\\033[1;37m'
        local GREEN='\\033[0;32m'
        local YELLOW='\\033[1;33m'
        local RED='\\033[0;31m'
        local BLUE='\\033[0;34m'
        local CYAN='\\033[1;36m'
        local PURPLE='\\033[1;35m'
        local GRAY='\\033[38;5;244m'
        local BOLD='\\033[1m'
        local ITALIC='\\033[3m'
        local COMAND='\\033[38;2;73;174;230m'
        local NC='\\033[0m' # No color
        
        local target_file="{self.home_dir}/.config/bin/target/target.txt"
        
        mkdir -p "$(dirname "$target_file")" 2>/dev/null
        
        if [ $# -eq 0 ]; then
            if [ -f "$target_file" ]; then
                rm -f "$target_file"
                echo -e "\\n${{CYAN}}[${{BOLD}}+${{NC}}${{CYAN}}]${{NC}} Target cleared successfully\\n"
            else
                echo -e "\\n${{YELLOW}}[${{BOLD}}!${{YELLOW}}]${{NC}} No target to clear\\n"
            fi
            return 0
        fi
        
        local ip_address="$1"
        local machine_name="$2"
        
        if [ -z "$ip_address" ] || [ -z "$machine_name" ]; then
            echo -e "\\n${{RED}}▋${{NC}} Error${{RED}}${{BOLD}}:${{NC}}${{ITALIC}} usage mode.${{NC}}"
            echo -e "${{GRAY}}—————————————————————${{NC}}"
            echo -e "  ${{CYAN}}• ${{NC}}${{COMAND}}settarget ${{NC}}192.168.1.100 Kali"
            echo -e "  ${{CYAN}}• ${{NC}}${{COMAND}}settarget ${{GRAY}}${{ITALIC}}(clear target)${{NC}}\\n"
            return 1
        fi
        
        if ! echo "$ip_address" | grep -qE '^[0-9]{{1,3}}\\.[0-9]{{1,3}}\\.[0-9]{{1,3}}\\.[0-9]{{1,3}}$'; then
            echo -e "\\n${{RED}}▋${{NC}} Error${{RED}}${{BOLD}}:${{NC}}"
            echo -e "${{GRAY}}————————${{NC}}"
            echo -e "${{RED}}[${{BOLD}}✘${{NC}}${{RED}}]${{NC}} Invalid IP format ${{YELLOW}}→${{NC}} ${{RED}}$ip_address${{NC}}"
            echo -e "${{BLUE}}${{BOLD}}[+] ${{NC}}Valid example:${{NC}} ${{GRAY}}192.168.1.100${{NC}}\\n"
            return 1
        fi
        
        if ! echo "$ip_address" | awk -F'.' '{{ 
            for(i=1; i<=4; i++) {{ 
                if($i < 0 || $i > 255) exit 1
                if(length($i) > 1 && substr($i,1,1) == "0") exit 1
            }}
        }}'; then
            echo -e "\\n${{RED}}[${{BOLD}}✘${{NC}}${{RED}}]${{NC}} Invalid IP ${{RED}}→${{NC}} ${{BOLD}}$ip_address${{NC}}"
            return 1
        fi
        
        echo "$ip_address $machine_name" > "$target_file"
        
        if [ $? -eq 0 ]; then
            echo -e "\\n${{YELLOW}}▌${{NC}}Target set successfully${{YELLOW}}${{BOLD}}:${{NC}}"
            echo -e "${{GRAY}}—————————————————————————————————${{NC}}"
            echo -e "${{CYAN}}→${{NC}} IP Address:${{GRAY}}...........${{NC}} ${{GREEN}}$ip_address${{NC}}"
            echo -e "${{CYAN}}→${{NC}} Machine Name:${{GRAY}}.........${{NC}} ${{GREEN}}$machine_name${{NC}}\\n"
        else
            echo -e "\\n${{RED}}[${{BOLD}}✘${{NC}}${{RED}}]${{NC}} Could not save the target\\n"
            return 1
        fi
        
        return 0
    }}
    """
        try:
            if os.path.exists(rc_path):
                with open(rc_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'function settarget()' in content or 'XFCE Installer: settarget function' in content:
                        print(f"{KaliStyle.WARNING} Function already exists in {rc_file}. Skipping.")
                        return True
            
            if os.path.exists(rc_path) and not os.access(rc_path, os.W_OK):
                print(f"{KaliStyle.ERROR} No write permissions for {rc_file}. Check permissions.")
                logging.error(f"No write permissions for {rc_path}")
                return False
            
            with open(rc_path, 'a', encoding='utf-8') as f:
                f.write(function_text)
            
            self.actions_taken.append({'type': 'file_append', 'dest': rc_path, 'content': function_text})
            print(f"{KaliStyle.SUCCESS} Function added to {rc_file}")
            return True
        except IOError as e:
            print(f"{KaliStyle.ERROR} Error writing to {rc_file}: {e}")
            logging.error(f"Error adding function: {str(e)}")
            return False

    def configure_genmon(self, plugin_id, script, modern_genmon, settings):
        command = shlex.quote(script)
        font = 'Cantarell Bold 11'
        if not modern_genmon:
            rc_file = Path(self.config_dir, 'xfce4', 'panel', f'genmon-{plugin_id}.rc')
            values = {'Command': command, 'UseLabel': '0', 'UpdatePeriod': '5000', 'Font': font}
            if rc_file.is_file():
                lines = rc_file.read_text(encoding='utf-8').splitlines()
                previous_values = dict(line.split('=', 1) for line in lines if '=' in line)
                if all(previous_values.get(key) == value for key, value in values.items()):
                    return True
                lines = [line for line in lines if line.partition('=')[0] not in values]
            else:
                lines = ['Text=']
            lines.extend(f'{key}={value}' for key, value in values.items())
            rc_file.parent.mkdir(parents=True, exist_ok=True)
            self.backup_local_path(rc_file)
            self.actions_taken.append({'type': 'file_copy', 'dest': rc_file})
            with rc_file.open('x', encoding='utf-8') as config:
                config.write('\n'.join(lines) + '\n')
            return True

        values = [('command', 'string', command), ('use-label', 'bool', 'false'),
                  ('update-period', 'int', '5000'), ('font', 'string', font)]
        return self.configure_panel_plugin(plugin_id, values, settings)

    def configure_panel_plugin(self, plugin_id, values, settings):
        channel = 'xfce4-panel'
        base = f'/plugins/plugin-{plugin_id}'
        for name, value_type, value in values:
            prop = f'{base}/{name}'
            if settings.get(prop) == value:
                continue
            if not self.set_xfconf_property(channel, prop, value_type, value):
                return False
            restore = ['xfconf-query', '-c', channel, '-p', prop]
            if prop in settings:
                restore += ['--create', '-t', value_type, '-s', settings[prop]]
            else:
                restore.append('--reset')
            self.actions_taken.append({'type': 'xfconf_command', 'command': restore})
        return True

    def add_panel_plugin(self, plugin_id, name):
        channel = 'xfce4-panel'
        prop = f'/plugins/plugin-{plugin_id}'
        if not self.set_xfconf_property(channel, prop, 'string', name):
            return False
        self.actions_taken.append({
            'type': 'xfconf_command',
            'command': ['xfconf-query', '-c', channel, '-p', prop, '--reset', '--recursive'],
        })
        return True

    def add_plugins_to_panel(self):
        print(f"\n{KaliStyle.INFO} Configuring XFCE panel monitors...")
        success, version = self.run_command(['dpkg-query', '-W', '-f=${Version}', 'xfce4-genmon-plugin'])
        if not success or not version.strip():
            return False
        version = version.strip().split(':', 1)[-1]
        modern_genmon = subprocess.run(['dpkg', '--compare-versions', version, 'ge', '4.2.0']).returncode == 0

        # Genmon saves its live settings when the panel quits.
        if not self.run_command(['xfce4-panel', '--quit'])[0]:
            return False
        checkpoint = len(self.actions_taken)
        configured = False
        try:
            if self.wait_for_panel(False):
                configured = self.configure_panel_monitors(modern_genmon)
        finally:
            if not configured:
                self.rollback(checkpoint)
            subprocess.Popen(['xfce4-panel'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            running = self.wait_for_panel(True)

        if configured and not running:
            self.rollback(checkpoint)
            subprocess.Popen(['xfce4-panel'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.wait_for_panel(True)
            return False
        if configured and running:
            print(f"{KaliStyle.SUCCESS} Panel monitors configured.")
        return configured and running

    def configure_panel_monitors(self, modern_genmon):
        channel = 'xfce4-panel'
        query = ['xfconf-query', '-c', channel]
        success, output = self.run_command(query + ['-p', '/panels'])
        panels = [int(line) for line in output.splitlines() if line.strip().isdigit()]
        if not success or not panels:
            print(f"{KaliStyle.ERROR} Could not find an active XFCE panel.")
            return False
        success, output = self.run_command(query + ['-p', '/panels', '-l'])
        if not success:
            return False
        panel_properties = set(output.splitlines())
        layouts = {}
        for panel in panels:
            prop = f'/panels/panel-{panel}/plugin-ids'
            output = ''
            if prop in panel_properties:
                success, output = self.run_command(query + ['-p', prop])
                if not success:
                    return False
            layouts[prop] = [int(line) for line in output.splitlines() if line.strip().isdigit()]
        panel_ids = [plugin_id for ids in layouts.values() for plugin_id in ids]

        success, output = self.run_command(query + ['-p', '/plugins', '-l', '-v'])
        if not success:
            return False
        plugins = {}
        settings = {}
        for line in output.splitlines():
            parts = line.split(maxsplit=1)
            if not parts:
                continue
            path = parts[0]
            value = parts[1] if len(parts) == 2 else ''
            settings[path] = value
            match = re.fullmatch(r'/plugins/plugin-(\d+)', path)
            if match:
                plugins[int(match[1])] = value

        scripts = {os.path.join(self.config_dir, 'bin', name): None
                   for name in ('target.sh', 'vpnip.sh', 'ethernet.sh')}
        for script in scripts:
            if not os.access(script, os.X_OK):
                print(f"{KaliStyle.ERROR} Panel script is missing or not executable: {script}")
                return False

        rc_dir = Path(self.config_dir, 'xfce4', 'panel')
        obsolete_ids = set()
        kali_command = '/usr/share/kali-themes/xfce4-panel-genmon-vpnip.sh'
        for plugin_id in panel_ids:
            if plugins.get(plugin_id) != 'genmon':
                continue
            try:
                args = shlex.split(settings.get(f'/plugins/plugin-{plugin_id}/command', ''))
            except ValueError:
                args = []
            rc_file = rc_dir / f'genmon-{plugin_id}.rc'
            usable_command = args and (args[0] in scripts or args[0] == kali_command or shutil.which(args[0]))
            if rc_file.is_file() and (not modern_genmon or not usable_command):
                legacy_command = next((line.removeprefix('Command=')
                                       for line in rc_file.read_text(encoding='utf-8').splitlines()
                                       if line.startswith('Command=')), '')
                try:
                    args = shlex.split(legacy_command) or args
                except ValueError:
                    pass
            if args and args[0] == kali_command:
                obsolete_ids.add(plugin_id)
            elif len(args) == 1 and args[0] in scripts:
                script = args[0]
                if scripts[script] is None:
                    scripts[script] = plugin_id
                else:
                    obsolete_ids.add(plugin_id)

        next_id = max([0, *plugins, *panel_ids]) + 1
        for script, plugin_id in scripts.items():
            if plugin_id is None:
                plugin_id = next_id
                if not self.add_panel_plugin(plugin_id, 'genmon'):
                    return False
                scripts[script] = plugin_id
                next_id += 1
            if not self.configure_genmon(plugin_id, script, modern_genmon, settings):
                return False

        monitor_ids = tuple(scripts.values())
        separator_config = self.configure_monitor_separators(layouts, plugins, settings, monitor_ids, next_id)
        if separator_config is None:
            return False
        monitor_group, separator_ids = separator_config
        cpu_ids = [plugin_id for plugin_id in panel_ids if plugins.get(plugin_id) == 'cpugraph']
        if cpu_ids:
            anchor = cpu_ids[0]
        else:
            # Target and VPN already mark the former CPU Graph position after an upgrade.
            target_id, vpn_id, _ = monitor_ids
            previous_panel = next(
                (ids for ids in layouts.values() if target_id in ids or vpn_id in ids),
                panel_ids,
            )
            system_plugins = ('systray', 'notification-plugin', 'clock')
            anchor = next(
                (plugin_id for plugin_id in previous_panel
                 if plugin_id in monitor_ids or plugins.get(plugin_id) in system_plugins),
                None,
            )

        removed_ids = obsolete_ids.union(cpu_ids, monitor_ids, separator_ids)
        main_panel = next(iter(layouts))
        for prop, ids in layouts.items():
            new_ids = []
            for plugin_id in ids:
                if plugin_id == anchor:
                    new_ids.extend(monitor_group)
                if plugin_id not in removed_ids:
                    new_ids.append(plugin_id)
            if anchor is None and prop == main_panel:
                new_ids.extend(monitor_group)
            if new_ids == ids:
                continue

            command = query + ['-p', prop]
            if not self.run_command(command + self.panel_order_args(new_ids))[0]:
                return False
            self.actions_taken.append({'type': 'xfconf_command', 'command': command + self.panel_order_args(ids)})
        return True

    def configure_monitor_separators(self, layouts, plugins, settings, monitor_ids, next_id):
        marker = 'dotfiles-monitor-spacing'
        managed_ids = {plugin_id for plugin_id, name in plugins.items()
                       if name == 'separator'
                       and settings.get(f'/plugins/plugin-{plugin_id}/{marker}') == 'true'}
        gaps = tuple(zip(monitor_ids, monitor_ids[1:]))
        existing = {}
        for ids in layouts.values():
            for left, separator_id, right in zip(ids, ids[1:], ids[2:]):
                if (left, right) in gaps and plugins.get(separator_id) == 'separator':
                    existing[left, right] = separator_id

        spare_ids = sorted(managed_ids.difference(existing.values()), reverse=True)
        group = [monitor_ids[0]]
        values = [('style', 'uint', '0'), ('expand', 'bool', 'false'), (marker, 'bool', 'true')]
        for gap in gaps:
            separator_id = existing.get(gap)
            if separator_id is None:
                if spare_ids:
                    separator_id = spare_ids.pop()
                else:
                    separator_id = next_id
                    next_id += 1
                    if not self.add_panel_plugin(separator_id, 'separator'):
                        return None
            if not self.configure_panel_plugin(separator_id, values, settings):
                return None
            managed_ids.add(separator_id)
            group.extend((separator_id, gap[1]))
        return group, managed_ids

    @staticmethod
    def panel_order_args(plugin_ids):
        if not plugin_ids:
            return ['--reset']
        args = ['--create', '--force-array']
        for plugin_id in plugin_ids:
            args.extend(('-t', 'int', '-s', str(plugin_id)))
        return args

    def wait_for_panel(self, running):
        command = [
            'gdbus', 'call', '--session', '--dest', 'org.freedesktop.DBus',
            '--object-path', '/org/freedesktop/DBus',
            '--method', 'org.freedesktop.DBus.NameHasOwner', 'org.xfce.Panel',
        ]
        expected = '(true,)' if running else '(false,)'
        for _ in range(40):
            success, output = self.run_command(command, timeout=2)
            if not success:
                break
            if output.strip() == expected:
                return True
            time.sleep(0.25)
        state = 'start' if running else 'stop'
        print(f"{KaliStyle.ERROR} The XFCE panel did not {state}. See install.log.")
        return False

    def remove_legacy_root_zshrc(self):
        # Earlier versions installed this exact link. Leave other root configs alone.
        root_zshrc = '/root/.zshrc'
        result = subprocess.run(['sudo', '-n', 'readlink', '--', root_zshrc],
                                capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.rstrip('\n') == os.path.join(self.home_dir, '.zshrc'):
            success, _ = self.run_command(['unlink', '--', root_zshrc], sudo=True)
            return success
        if result.stderr:
            logging.error("Could not inspect %s: %s", root_zshrc, result.stderr.strip())
            return False
        return True

    def setup_dotfiles(self):
        print(f"\n{KaliStyle.INFO} Setting up dotfiles...")
        self.copy_local_file(os.path.join(self.script_dir, '.zshrc'),
                             os.path.join(self.home_dir, '.zshrc'))
        return True

    def install_neovim(self):
        print(f"\n{KaliStyle.INFO} Installing Neovim and NvChad...")
        if platform.machine() == 'x86_64':
            archive = os.path.join(self.script_dir, 'nvim-x86_64.tar.gz')
            opt_dir = os.path.join(self.home_dir, '.local', 'opt')
            os.makedirs(opt_dir, exist_ok=True)
            dest = os.path.join(opt_dir, 'nvim-linux-x86_64')
            with tempfile.TemporaryDirectory(dir=opt_dir) as staging:
                with tarfile.open(archive, 'r:gz') as nvim_tar:
                    nvim_tar.extractall(staging, filter='data')
                staged_nvim = os.path.join(staging, 'nvim-linux-x86_64')
                success, _ = self.run_command([os.path.join(staged_nvim, 'bin', 'nvim'), '--version'])
                if not success:
                    return False
                self.backup_local_path(dest)
                self.actions_taken.append({'type': 'dir_copy', 'dest': dest})
                os.rename(staged_nvim, dest)
        elif not shutil.which('nvim'):
            print(f"{KaliStyle.WARNING} Install Neovim 0.11 or later for your architecture to use NvChad.")
            return True

        nvim_config = os.path.join(self.config_dir, 'nvim')
        if os.path.lexists(nvim_config):
            print(f"{KaliStyle.INFO} Using existing Neovim configuration")
            return True

        os.makedirs(self.config_dir, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=self.config_dir) as staging:
            staged_config = os.path.join(staging, 'nvim')
            success, _ = self.run_command(
                ['git', 'clone', 'https://github.com/NvChad/starter', staged_config]
            )
            if not success:
                return False
            self.actions_taken.append({'type': 'dir_copy', 'dest': nvim_config})
            os.rename(staged_config, nvim_config)
        print(f"{KaliStyle.SUCCESS} Neovim and NvChad installed")
        return True

    def install_extract_ports(self):
        print(f"\n{KaliStyle.INFO} Installing extractPorts...")
        extractports_path = os.path.join(self.script_dir, "extractPorts.py")
        dest_path = "/usr/bin/extractPorts.py"
        if os.path.exists(extractports_path):
            if os.path.exists(dest_path):
                print(f"{KaliStyle.WARNING} extractPorts already installed, skipping.")
                return True
            self.actions_taken.append({'type': 'file_copy', 'dest': dest_path, 'sudo': True})
            success, _ = self.run_command(['install', '-m', '0755', '--', extractports_path, dest_path], sudo=True)
            if success:
                print(f"{KaliStyle.SUCCESS} extractPorts installed")
            return success
        return False

    def setup_aliases(self):
        print(f"\n{KaliStyle.INFO} Setting up aliases...")
        zshrc_path = f"{self.home_dir}/.zshrc"
        
        aliases = [
            f"\n# Aliases\nalias {self.current_user}='su {self.current_user}'",
            "\nalias bat='batcat'",
        ]
        try:
            with open(zshrc_path, 'a') as f:
                f.writelines(aliases)
            print(f"{KaliStyle.SUCCESS} Aliases configured")
            return True
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error setting aliases in {zshrc_path}: {str(e)}")
            logging.error(f"Error setting aliases: {str(e)}")
            return False

    def install_fonts(self):
        print(f"\n{KaliStyle.INFO} Installing JetBrainsMono fonts...")
        fonts_archive = os.path.join(self.script_dir, "JetBrainsMono.zip")
        fonts_dir = os.path.join(self.home_dir, '.local', 'share', 'fonts')
        dest = os.path.join(fonts_dir, 'JetBrainsMono')
        os.makedirs(fonts_dir, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=fonts_dir) as staging:
            with zipfile.ZipFile(fonts_archive) as archive:
                archive.extractall(staging)
            self.backup_local_path(dest)
            self.actions_taken.append({'type': 'dir_copy', 'dest': dest})
            os.rename(os.path.join(staging, 'JetBrainsMono'), dest)
        success, _ = self.run_command(['fc-cache', '-f', fonts_dir])
        if success:
            print(f"{KaliStyle.SUCCESS} Fonts installed")
        return success

    def install_sudo_plugin(self):
        source = os.path.join(self.script_dir, 'sudo-plugin', 'sudo.plugin.zsh')
        dest = os.path.join(self.home_dir, '.local', 'share', 'sudo-plugin', 'sudo.plugin.zsh')
        self.copy_local_file(source, dest)
        print(f"{KaliStyle.SUCCESS} Zsh sudo plugin installed for {self.current_user}")
        return True

    def install_terminator_config(self):
        return self.install_config_folder(
            os.path.join(self.script_dir, "terminator"),
            os.path.join(self.home_dir, '.config', 'terminator'),
            "Terminator"
        )

    def install_kitty_config(self):
        return self.install_config_folder(
            os.path.join(self.script_dir, "kitty"),
            os.path.join(self.home_dir, '.config', 'kitty'),
            "Kitty"
        )

    def install_config_folder(self, source_dir, dest_dir, config_name):
        print(f"\n{KaliStyle.INFO} Installing {config_name} configuration...")
        if os.path.lexists(dest_dir):
            if os.path.isdir(dest_dir):
                print(f"{KaliStyle.WARNING} {config_name} configuration already exists, skipping.")
                return True
            else:
                self.backup_local_path(dest_dir)
        if os.path.isdir(source_dir):
            self.actions_taken.append({'type': 'dir_copy', 'dest': dest_dir})
            shutil.copytree(source_dir, dest_dir)
            print(f"{KaliStyle.SUCCESS} {config_name} configuration installed")
            return True
        return False

    def setup_wallpaper(self):
        print(f"\n{KaliStyle.INFO} Setting up wallpaper...")
        wallpaper_source_dir = os.path.join(self.script_dir, "wallpaper")
        wallpaper_file = os.path.join(wallpaper_source_dir, "kali-simple-3840x2160.png")
        wallpaper_dest_dir = os.path.join(self.pictures_dir, "wallpaper")
        wallpaper_dest_path = os.path.join(wallpaper_dest_dir, "kali-simple-3840x2160.png")

        try:
            if not os.path.exists(wallpaper_file):
                print(f"{KaliStyle.ERROR} Wallpaper not found in {wallpaper_file}")
                return False

            os.makedirs(wallpaper_dest_dir, exist_ok=True)
            self.copy_local_file(wallpaper_file, wallpaper_dest_path)
            print(f"{KaliStyle.INFO} Wallpaper copied to {wallpaper_dest_path}")

            channel = 'xfce4-desktop'
            _, output = self.run_command(['xfconf-query', '-c', channel, '-p', '/backdrop', '-l'])
            desktop_properties = [
                prop for prop in output.splitlines()
                if prop.endswith('/last-image') and '/workspace' in prop
                and 'lockscreen' not in prop.lower() and 'lock-screen' not in prop.lower()
            ]
            if not desktop_properties:
                _, output = self.run_command(['xrandr', '--current'])
                monitors = [line.split()[0] for line in output.splitlines() if ' connected' in line]
                desktop_properties = [
                    f'/backdrop/screen0/monitor{monitor}/workspace0/last-image'
                    for monitor in (monitors or ['0'])
                ]

            for prop in desktop_properties:
                backdrop = prop.removesuffix('/last-image')
                if not self.set_xfconf_property(channel, prop, 'string', wallpaper_dest_path):
                    return False
                if not self.set_xfconf_property(channel, f'{backdrop}/image-style', 'int', '5'):
                    return False

            success, _ = self.run_command(['xfdesktop', '--reload'])
            if success:
                print(f"{KaliStyle.SUCCESS} Wallpaper configuration applied")
            return success

        except Exception as e:
            print(f"{KaliStyle.ERROR} Error setting wallpaper: {str(e)}")
            logging.error(f"Error in setup_wallpaper: {str(e)}")
            return False

    def setup_browser_wallpaper(self):
        target_dir = "/usr/share/kali-defaults/web/images"
        if not os.path.isdir(target_dir):
            print(f"{KaliStyle.INFO} Kali browser assets are unavailable. Skipping browser wallpaper.")
            return True

        filename = "browser-home-page-banner.jpg"
        source = os.path.join(self.script_dir, "wallpaper", filename)
        target = os.path.join(target_dir, filename)
        if os.path.lexists(target):
            backup = f"{target}.backup.{uuid4().hex}"
            success, _ = self.run_command(['mv', '-T', '--', target, backup], sudo=True)
            if not success:
                return False
            self.actions_taken.append({
                'type': 'backup', 'original': target, 'backup': backup, 'sudo': True,
            })
        self.actions_taken.append({'type': 'file_copy', 'dest': target, 'sudo': True})
        success, _ = self.run_command(['install', '-m', '0644', '--', source, target], sudo=True)
        if success:
            print(f"{KaliStyle.SUCCESS} Browser wallpaper configured correctly.")
        return success

    def setup_ctf_folders(self):
        print(f"\n{KaliStyle.INFO} Setting up CTF folders...")
        ctf_folders = [
            "/root/machines_vuln/HTB",
            "/root/machines_vuln/Vulnhub",
            "/root/machines_vuln/DockerLabs"
        ]

        try:
            for folder in ctf_folders:
                check_result = subprocess.run(['sudo', 'test', '-d', folder], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if check_result.returncode == 0:
                    print(f"{KaliStyle.WARNING} Folder {folder} already exists")
                    continue
                if not self.run_command(['mkdir', '-p', folder], sudo=True)[0]:
                    return False
                self.actions_taken.append({'type': 'dir_copy', 'dest': folder, 'sudo': True})
                print(f"{KaliStyle.SUCCESS} Created folder {folder}")
            print(f"\n{KaliStyle.SUCCESS} CTF folders configured")
            return True
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error creating CTF folders: {str(e)}")
            logging.error(f"Error in setup_ctf_folders: {str(e)}")
            return False

    def configure_keyboard_shortcuts(self):
        print(f"\n{KaliStyle.INFO} Setting up keyboard shortcuts...")
        
        # Verificar que flameshot esté instalado
        success, _ = self.run_command(['which', 'flameshot'], quiet=True)
        if not success:
            print(f"{KaliStyle.WARNING} Flameshot not found, installing...")
            success, _ = self.run_command(['apt', 'update'], sudo=True, quiet=True)
            success, _ = self.run_command(['apt', 'install', '-y', 'flameshot'], sudo=True, quiet=True)
            if not success:
                print(f"{KaliStyle.ERROR} Failed to install flameshot")
                return False
            print(f"{KaliStyle.SUCCESS} Flameshot installed successfully")
        
        # Remove conflicting default shortcuts
        print(f"{KaliStyle.INFO} Removing conflicting default shortcuts...")
        
        screenshot_bindings = [
            '<Print>', '<Alt><Print>', '<Shift><Print>', '<Ctrl><Print>', 
            '<Ctrl><Shift><Print>', '<Ctrl><Alt><Print>', 'Print',
            '<Primary><Print>', '<Primary><Alt><Print>'
        ]
        
        for binding in screenshot_bindings:
            self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', f'/commands/custom/{binding}', '-r'], quiet=True)
            self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', f'/commands/default/{binding}', '-r'], quiet=True)
            # También remover de xfwm4 (window manager shortcuts)
            self.run_command(['xfconf-query', '-c', 'xfwm4', '-p', f'/default/{binding}', '-r'], quiet=True)
            self.run_command(['xfconf-query', '-c', 'xfwm4', '-p', f'/custom/{binding}', '-r'], quiet=True)

        # Remove Super_L conflict (often bound to Whisker Menu)
        self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', '/commands/custom/<Super>L', '-r'], quiet=True)
        self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', '/commands/custom/Super_L', '-r'], quiet=True)
        # Remove any existing Super+Return conflict
        self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', '/commands/custom/<Super>Return', '-r'], quiet=True)

        # Remove default Super + E for Thunar (case insensitive variants)
        for binding in ['<Super>E', '<Super>e']:
            self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', f'/commands/custom/{binding}', '-r'], quiet=True)
            self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', f'/commands/default/{binding}', '-r'], quiet=True)

        # Deshabilitar el servicio de screenshots por defecto de XFCE si existe
        self.run_command(['pkill', '-f', 'xfce4-screenshooter'], quiet=True)
        
        # Set Nautilus as default file manager for directories
        try:
            subprocess.run(['xdg-mime', 'default', 'org.gnome.Nautilus.desktop', 'inode/directory'], 
                        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(['xdg-mime', 'default', 'org.gnome.Nautilus.desktop', 'application/x-gnome-saved-search'], 
                        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"{KaliStyle.SUCCESS} Nautilus set as default file manager")
        except subprocess.CalledProcessError:
            print(f"{KaliStyle.WARNING} Could not set Nautilus as default file manager")

        # Configurar flameshot primero (antes de crear el atajo)
        print(f"{KaliStyle.INFO} Configuring flameshot...")
        
        # Crear directorio de configuración de flameshot si no existe
        flameshot_config_dir = os.path.expanduser("~/.config/flameshot")
        os.makedirs(flameshot_config_dir, exist_ok=True)
        
        # Inicializar flameshot en background si no está corriendo
        subprocess.Popen(['flameshot'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)  # Dar tiempo para que se inicie
        
        shortcuts = [
            {"name": "Terminator", "command": "terminator", "shortcut": "<Super>Return"},
            {"name": "Obsidian", "command": "obsidian", "shortcut": "<Super><Shift>O"},
            {"name": "Screenshot", "command": "flameshot gui", "shortcut": "Print"},
            {"name": "Screenshot Alt", "command": "flameshot gui", "shortcut": "<Print>"},  # Backup
            {"name": "Burpsuite", "command": "burpsuite", "shortcut": "<Super><Shift>B"},
            {"name": "Firefox", "command": "firefox", "shortcut": "<Super><Shift>F"},
            {"name": "File Manager", "command": "nautilus --no-desktop", "shortcut": "<Super>E"}
        ]

        success_count = 0
        for shortcut in shortcuts:
            base_path = f"/commands/custom/{shortcut['shortcut']}"
            
            # Primero intentar remover cualquier binding existente
            self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', base_path, '-r'], quiet=True)
            
            # Esperar un momento
            time.sleep(0.2)
            
            # Configurar el nuevo atajo
            success, _ = self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', base_path, '-n', '-t', 'string', '-s', shortcut['command']], quiet=True)
            
            if success:
                # Verificar que se estableció correctamente
                verify_success, verify_output = self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', base_path], quiet=True)
                if verify_success and shortcut['command'] in verify_output:
                    print(f"{KaliStyle.SUCCESS} Shortcut configured: {shortcut['name']} ({shortcut['shortcut']})")
                    success_count += 1
                else:
                    print(f"{KaliStyle.WARNING} Shortcut may not be working: {shortcut['name']}")
            else:
                # Si falla, intentar sin -n (sobrescribir)
                success, _ = self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', base_path, '-s', shortcut['command']], quiet=True)
                if success:
                    print(f"{KaliStyle.SUCCESS} Shortcut configured (overwrite): {shortcut['name']} ({shortcut['shortcut']})")
                    success_count += 1
                else:
                    print(f"{KaliStyle.ERROR} Failed to configure shortcut: {shortcut['name']}")

        # Configuración específica adicional para flameshot
        if success_count > 0:
            print(f"{KaliStyle.INFO} Applying additional flameshot configuration...")
            
            # Crear un autostart para flameshot si no existe
            autostart_dir = os.path.expanduser("~/.config/autostart")
            os.makedirs(autostart_dir, exist_ok=True)
            autostart_file = os.path.join(autostart_dir, "flameshot.desktop")
            
            if not os.path.exists(autostart_file):
                # Autostart completamente compatible con XFCE (sin referencias a GNOME)
                autostart_content = """[Desktop Entry]
Type=Application
Name=Flameshot
Comment=Powerful yet simple to use screenshot software
Exec=flameshot
Icon=flameshot
Terminal=false
StartupNotify=false
Hidden=false
Categories=Graphics;Photography;
X-XFCE-Autostart-enabled=true"""
                
                with open(autostart_file, 'w') as f:
                    f.write(autostart_content)
                print(f"{KaliStyle.SUCCESS} Flameshot autostart configured for XFCE")
            
            
        print(f"{KaliStyle.INFO} Keyboard shortcuts applied. Configured {success_count}/{len(shortcuts)} shortcuts.")
        print(f"{KaliStyle.INFO} If shortcuts don't work immediately, try logging out and back in.")
        return True

    def remove_workspace_delete_shortcut(self):
        print(f"\n{KaliStyle.INFO} Removing Alt+Delete shortcut for deleting workspace...")
        self.run_command(['xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-p', '/xfwm4/custom/<Alt>Delete', '-r'], quiet=True)
        print(f"{KaliStyle.SUCCESS} Shortcut removed")
        return True

    def disable_action_buttons_lock_screen(self):
        print(f"\n{KaliStyle.INFO} Disabling Lock Screen in Action Buttons...")
        try:
            success, output = self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', '/plugins', '-l', '-v'])
            if not success:
                print(f"{KaliStyle.ERROR} Failed to query plugins")
                return False

            actions_id = None
            for line in output.splitlines():
                parts = line.split(maxsplit=1)
                if len(parts) == 2 and parts[1].strip() == 'actions':
                    match = re.match(r'/plugins/plugin-(\d+)', parts[0])
                    if match:
                        actions_id = match.group(1)
                        break

            if not actions_id:
                print(f"{KaliStyle.WARNING} Action Buttons plugin not found. Skipping its configuration.")
                return True

            # Get current items
            success, output = self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{actions_id}/items'], quiet=True)
            if success and output.strip():
                current_items = [l.strip() for l in output.splitlines() if l.strip()]
            else:
                current_items = []

            new_items = [item for item in current_items if item != '+lock-screen']

            if len(new_items) < len(current_items):
                self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{actions_id}/items', '-r'], quiet=True)
                if new_items:
                    args = ['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{actions_id}/items', '--create', '-a']
                    for item in new_items:
                        args += ['-t', 'string', '-s', item]
                    self.run_command(args, quiet=True)
                print(f"{KaliStyle.SUCCESS} Lock Screen disabled in Action Buttons")
            else:
                print(f"{KaliStyle.WARNING} Lock Screen already disabled or not present.")

            return True
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error disabling Lock Screen in Action Buttons: {str(e)}")
            return False

    def set_xfconf_property(self, channel, prop, value_type, value):
        success, _ = self.run_command([
            'xfconf-query', '-c', channel, '-p', prop,
            '-t', value_type, '-s', value, '--create',
        ])
        if not success:
            print(f"{KaliStyle.ERROR} Could not set {channel}:{prop}. See install.log.")
        return success

    def disable_desktop_icons(self):
        print(f"\n{KaliStyle.INFO} Disabling all desktop icons...")
        channel = 'xfce4-desktop'
        properties = [('/desktop-icons/style', 'int', '0')]
        properties.extend(
            (f'/desktop-icons/file-icons/show-{item}', 'bool', 'false')
            for item in ('filesystem', 'home', 'removable', 'trash')
        )
        for prop, value_type, value in properties:
            if not self.set_xfconf_property(channel, prop, value_type, value):
                return False
        print(f"{KaliStyle.SUCCESS} All desktop icons disabled")
        return True

    def configure_clock(self):
        print(f"\n{KaliStyle.INFO} Configuring the XFCE clock...")
        try:
            success, output = self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', '/plugins', '-l', '-v'])
            if not success:
                print(f"{KaliStyle.ERROR} Failed to query plugins")
                return False

            clock_id = None
            for line in output.splitlines():
                parts = line.split(maxsplit=1)
                if len(parts) == 2 and parts[1].strip() == 'clock':
                    match = re.match(r'/plugins/plugin-(\d+)', parts[0])
                    if match:
                        clock_id = int(match.group(1))
                        break

            if not clock_id:
                print(f"{KaliStyle.WARNING} Clock plugin not found. Skipping clock configuration.")
                return True

            properties = (
                ('mode', 'uint', '4'),
                ('show-military', 'bool', 'false'),
                ('show-meridiem', 'bool', 'false'),
                ('show-seconds', 'bool', 'false'),
            )
            for name, value_type, value in properties:
                prop = f'/plugins/plugin-{clock_id}/{name}'
                if not self.set_xfconf_property('xfce4-panel', prop, value_type, value):
                    return False

            print(f"{KaliStyle.SUCCESS} Clock configured to LCD 12-hour format without AM/PM")
            return True
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error configuring clock: {str(e)}")
            return False

    def show_final_message(self):
        time.sleep(2)
        os.system('clear')
        print(f"\n\t\t[{KaliStyle.BLUE}{KaliStyle.BOLD}+{KaliStyle.RESET}] Installation Summary [{KaliStyle.BLUE}{KaliStyle.BOLD}+{KaliStyle.RESET}]\n\n")

        print(f"[{KaliStyle.BLUE}{KaliStyle.BOLD}+{KaliStyle.RESET}] Keyboard Shortcuts")
        shortcuts = [
            ("Terminator", "Super + Enter"),
            ("Flameshot", "Print"),
            ("Firefox", "Super + Shift + F"),
            ("Obsidian", "Super + Shift + O"),
            ("Burpsuite", "Super + Shift + B"),
            ("Nautilus", "Super + E")
        ]
        for name, shortcut in shortcuts:
            print(f"   {KaliStyle.YELLOW}▸{KaliStyle.RESET} {KaliStyle.WHITE}{name:<12}{KaliStyle.RESET} {KaliStyle.GREY}→{KaliStyle.RESET} {KaliStyle.TURQUOISE}{shortcut}{KaliStyle.RESET}")
        
        print()
        print(f"[{KaliStyle.BLUE}{KaliStyle.BOLD}+{KaliStyle.RESET}] Development Tools")
        tools = [
            ("Neovim", "Advanced text editor with NvChad"),
            ("ZSH", "Enhanced shell with custom configuration"),
            ("FZF", "Fuzzy finder for quick navigation"),
            ("LSD", "Modern replacement for 'ls' command"),
            ("BAT", "Syntax highlighting for file viewing"),
            ("Terminator", "Advanced terminal multiplexer")
        ]
        for name, desc in tools:
            print(f"   {KaliStyle.YELLOW}▸{KaliStyle.RESET} {KaliStyle.WHITE}{name:<12}{KaliStyle.RESET} {KaliStyle.GREY}→{KaliStyle.RESET} {desc}")
        
        print()
        print(f"[{KaliStyle.BLUE}{KaliStyle.BOLD}+{KaliStyle.RESET}] XFCE Panel Plugins")
        plugins = [
            ("Target Monitor", "Panel plugin for target IP display"),
            ("VPN IP Monitor", "Panel plugin for VPN IP display"),
            ("Ethernet Monitor", "Panel plugin for Ethernet IP display")
        ]
        for name, desc in plugins:
            print(f"   {KaliStyle.YELLOW}▸{KaliStyle.RESET} {KaliStyle.WHITE}{name:<18}{KaliStyle.RESET} {KaliStyle.GREY}→{KaliStyle.RESET} {desc}")
        
        print()
        print(f"[{KaliStyle.BLUE}{KaliStyle.BOLD}+{KaliStyle.RESET}] Additional Features")
        features = [
            ("Custom Wallpapers", "Desktop and browser backgrounds"),
            ("CTF Directories", "Organized folders for pentesting"),
            ("ExtractPorts Tool", "Network scanning utility"),
            ("Custom Aliases", "Enhanced command shortcuts"),
            ("JetBrains Mono", "Professional coding font"),
            ("settarget Function", "Shell function to set target easily")
        ]
        for name, desc in features:
            print(f"   {KaliStyle.YELLOW}▸{KaliStyle.RESET} {KaliStyle.WHITE}{name:<17}{KaliStyle.RESET} {KaliStyle.GREY}→{KaliStyle.RESET} {desc}")
        
        print(f"\n{KaliStyle.TURQUOISE}══════════════════════════════════════════════════{KaliStyle.RESET}")
        print(f"\n{KaliStyle.WARNING}{KaliStyle.BOLD} Important Notes:{KaliStyle.RESET}")
        print(f"  • Click on IP addresses to copy them to clipboard")
        print(f"  • Use {KaliStyle.APT_COLOR}settarget{KaliStyle.RESET} <IP> <Name> to set target")
        print(f"  • Example: {KaliStyle.APT_COLOR}settarget{KaliStyle.RESET} 192.168.1.100 WebServer")
        print(f"  • Use {KaliStyle.APT_COLOR}settarget{KaliStyle.RESET} (no args) to clear target")
        print(f"  • If panel appears corrupted, run: {KaliStyle.APT_COLOR}xfce4-panel{KaliStyle.RESET} {KaliStyle.GREEN}--restart{KaliStyle.RESET}")
        print(f"  • Or logout and login again")
        print(f"  • If shortcuts don't work immediately, log out/in or run 'xfce4-panel --restart'")
        print(f"\n\t\t\t{KaliStyle.RED}{KaliStyle.BOLD}H4PPY H4CK1NG!{KaliStyle.RESET}")

    def rollback(self, checkpoint=0):
        print(f"{KaliStyle.WARNING} Rolling back changes...")
        failures = []
        for action in reversed(self.actions_taken[checkpoint:]):
            try:
                kind = action['type']
                if kind in ('file_copy', 'file_create', 'dir_copy'):
                    dest = action['dest']
                    if action.get('sudo'):
                        command = ['rm', '-f', '--', dest] if kind != 'dir_copy' else ['rmdir', '--', dest]
                        if not self.run_command(command, sudo=True)[0]:
                            raise OSError(f"Could not remove {dest}")
                    elif os.path.lexists(dest):
                        if kind == 'dir_copy' and not os.path.islink(dest):
                            shutil.rmtree(dest)
                        else:
                            os.unlink(dest)
                elif kind == 'backup':
                    backup, original = action['backup'], action['original']
                    if action.get('sudo'):
                        if not self.run_command(['mv', '-T', '--', backup, original], sudo=True)[0]:
                            raise OSError(f"Could not restore {original} from {backup}")
                    else:
                        os.replace(backup, original)
                    print(f"{KaliStyle.SUCCESS} Restored {original} from backup")
                elif kind == 'xfconf_command':
                    if not self.run_command(action['command'])[0]:
                        raise OSError('Could not restore the XFCE panel configuration')
                elif kind == 'package':
                    if not self.run_command(['apt', 'remove', '-y', action['pkg']], sudo=True)[0]:
                        raise OSError(f"Could not remove {action['pkg']}")
                elif kind == 'file_append':
                    rc = Path(action['dest'])
                    if rc.exists():
                        content = rc.read_text(encoding='utf-8')
                        rc.write_text(content.replace(action['content'], '', 1), encoding='utf-8')
            except OSError as e:
                failures.append(action)
                print(f"{KaliStyle.WARNING} Rollback error: {e}")
                logging.error("Rollback error: %s", e)
        self.actions_taken[checkpoint:] = reversed(failures)
        if failures:
            print(f"{KaliStyle.WARNING} Rollback completed with {len(failures)} error(s)")
        else:
            print(f"{KaliStyle.SUCCESS} Recorded changes rolled back")

    def set_panel_background_color(self):
        print(f"\n{KaliStyle.INFO} Setting panel background color to #0E0F12 with alpha 0.95...")
        try:
            if not self.set_xfconf_property('xfce4-panel', '/panels/panel-1/background-style', 'uint', '1'):
                return False
            args = ['xfconf-query', '-c', 'xfce4-panel', '-p', '/panels/panel-1/background-rgba', '--create', '-a',
                    '-t', 'double', '-s', '0.0549', '-t', 'double', '-s', '0.0588',
                    '-t', 'double', '-s', '0.0706', '-t', 'double', '-s', '0.95']
            if not self.run_command(args)[0]:
                return False
            print(f"{KaliStyle.SUCCESS} Panel color set")
            return True
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error setting panel color: {str(e)}")
            return False

    def set_workspace_miniature_view(self):
        print(f"\n{KaliStyle.INFO} Setting workspace switcher to miniature view with 2 rows...")
        try:
            # Encontrar ID del pager (workspace switcher)
            success, output = self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', '/plugins', '-l', '-v'])
            if not success:
                return False

            pager_id = None
            for line in output.splitlines():
                parts = line.split(maxsplit=1)
                if len(parts) == 2 and parts[1].strip() == 'pager':
                    match = re.match(r'/plugins/plugin-(\d+)', parts[0])
                    if match:
                        pager_id = match.group(1)
                        break

            if not pager_id:
                print(f"{KaliStyle.WARNING} Workspace switcher plugin not found. Skipping its configuration.")
                return True

            # Configurar vista en miniatura
            success1, _ = self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{pager_id}/miniature-view', '-t', 'bool', '-s', 'true', '--create'])
            
            # CORRECCIÓN: Configurar número de filas a 2
            success2, _ = self.run_command(['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{pager_id}/rows', '-t', 'int', '-s', '2', '--create'])
            
            # También asegurar que el número de workspaces sea múltiplo de 2 para que se vea bien
            # Verificar cuántos workspaces hay actualmente
            success_ws, ws_output = self.run_command(['xfconf-query', '-c', 'xfwm4', '-p', '/general/workspace_count'])
            if success_ws:
                current_workspaces = int(ws_output.strip())
                print(f"{KaliStyle.INFO} Current workspaces: {current_workspaces}")
                
                # Si no es par, ajustar a 4 workspaces para que se vea bien en 2 filas
                if current_workspaces % 2 != 0 or current_workspaces < 2:
                    self.run_command(['xfconf-query', '-c', 'xfwm4', '-p', '/general/workspace_count', '-t', 'int', '-s', '4'])
                    print(f"{KaliStyle.INFO} Adjusted workspaces to 4 for better layout")

            if success1 and success2:
                print(f"{KaliStyle.SUCCESS} Workspace switcher set to miniature view with 2 rows")
                return True
            else:
                print(f"{KaliStyle.ERROR} Failed to configure workspace switcher")
                return False
                
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error setting workspace view: {str(e)}")
            logging.error(f"Error in set_workspace_miniature_view: {str(e)}")
            return False

    def set_menu_logo(self):
        print(f"\n{KaliStyle.INFO} Setting menu logo...")
        channel = 'xfce4-panel'
        success, output = self.run_command(['xfconf-query', '-c', channel, '-p', '/plugins', '-l', '-v'])
        if not success:
            return False

        menus = {}
        for line in output.splitlines():
            path, _, plugin = line.strip().partition(' ')
            if re.fullmatch(r'/plugins/plugin-\d+', path):
                menus[plugin.strip()] = path
        menu = menus.get('whiskermenu') or menus.get('applicationsmenu')
        if not menu:
            print(f"{KaliStyle.WARNING} No supported menu plugin found. Skipping the menu logo.")
            return True

        logo_source = os.path.join(self.script_dir, 'logo-menu.png')
        logo_dest = os.path.join(self.pictures_dir, 'logo-menu.png')
        self.copy_local_file(logo_source, logo_dest)
        if not self.set_xfconf_property(channel, f'{menu}/button-icon', 'string', logo_dest):
            return False
        if not self.set_xfconf_property(channel, f'{menu}/show-button-title', 'bool', 'false'):
            return False
        print(f"{KaliStyle.SUCCESS} Menu logo set")
        return True

    def run(self):
        checks = [
            (self.check_os, "Operating System"),
            (self.check_required_files, "Required Files"),
            (self.check_xfce_environment, "XFCE Environment"),
            (self.check_sudo_privileges, "Sudo Privileges"),
        ]
        
        for check_func, description in checks:
            if not check_func():
                print(f"{KaliStyle.ERROR} {description} check failed")
                return False

        os.system('clear')
        self.show_banner()

        tasks = [
            (self.remove_legacy_root_zshrc, "Legacy root shell link cleanup"),
            (self.install_additional_packages, "Additional packages installation"),
            (self.setup_dotfiles, "Dotfiles setup"),
            (self.install_neovim, "Neovim and NvChad installation"),
            (self.setup_aliases, "Aliases setup"),
            (self.install_extract_ports, "extractPorts installation"),
            (self.install_fonts, "Fonts installation"),
            (self.install_sudo_plugin, "Sudo plugin installation"),
            (self.install_terminator_config, "Terminator configuration"),
            (self.install_kitty_config, "Kitty configuration"),
            (self.configure_keyboard_shortcuts, "Keyboard shortcuts configuration"),
            (self.remove_workspace_delete_shortcut, "Removing workspace delete shortcut"),
            (self.disable_action_buttons_lock_screen, "Disabling lock screen in action buttons"),
            (self.setup_wallpaper, "Wallpaper setup"),
            (self.setup_browser_wallpaper, "Browser wallpaper setup"),
            (self.setup_ctf_folders, "CTF folders setup"),
            (self.copy_files, "Copying configuration files"),
            (self.set_permissions, "Setting file permissions"),
            (self.add_settarget_function, "Adding settarget function"),
            (self.set_panel_background_color, "Panel background color setup"),
            (self.set_workspace_miniature_view, "Workspace miniature view setup"),
            (self.set_menu_logo, "Menu logo setup"),
            (self.disable_desktop_icons, "Disabling desktop icons"),
            (self.configure_clock, "Clock configuration"),
            (self.add_plugins_to_panel, "Adding panel plugins")
        ]

        total_tasks = len(tasks)

        try:
            for i, (task, description) in enumerate(tasks, 1):
                print(f"\n{KaliStyle.GREY}────────────────────────────────────────{KaliStyle.RESET}")
                print(f"{KaliStyle.INFO} ({i}/{total_tasks}) Starting {description}...")
                if not task():
                    print(f"{KaliStyle.ERROR} Error in {description}")
                    self.rollback()
                    return False
                time.sleep(0.5)
            print()

            self.show_final_message()
            logging.info("Installation completed successfully")
            return True

        except KeyboardInterrupt:
            print(f"\n{KaliStyle.WARNING} Installation interrupted")
            self.rollback()
            return False
        except Exception as e:
            print(f"{KaliStyle.ERROR} Error: {str(e)}")
            logging.error(f"General error in run: {str(e)}")
            self.rollback()
            return False

if __name__ == "__main__":
    try:
        installer = CombinedInstaller()
        success = installer.run()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{KaliStyle.WARNING} Installation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n{KaliStyle.ERROR} Critical error: {str(e)}")
        sys.exit(1)
