# Doom for Nushell. Installed as ~/.local/share/nushell/vendor/autoload/doom.nu
def --wrapped doom [...args] { ^($env.HOME | path join ".local/share/doom/doom") ...$args }
$env.config.show_banner = false
$env.config.hooks.command_not_found = {|name| ^($env.HOME | path join ".local/share/doom/doom") react notfound $name; null }
if ($env.DOOM_BANNER? | default "1") != "0" and (is-terminal --stdout) { doom banner }
