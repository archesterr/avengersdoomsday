# Stark for Nushell. Installed as ~/.local/share/nushell/vendor/autoload/stark.nu
def --wrapped jarvis [...args] { ^($env.HOME | path join ".local/share/stark/stark") ...$args }
def --wrapped stark [...args] { ^($env.HOME | path join ".local/share/stark/stark") ...$args }
$env.config.show_banner = false
$env.config.hooks.command_not_found = {|name| ^($env.HOME | path join ".local/share/stark/stark") react notfound $name; null }
if ($env.STARK_BANNER? | default "1") != "0" and (is-terminal --stdout) { stark banner }
