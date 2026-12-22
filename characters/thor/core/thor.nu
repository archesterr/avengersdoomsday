# Thor for Nushell. Installed as ~/.local/share/nushell/vendor/autoload/thor.nu
def --wrapped thor [...args] { ^($env.HOME | path join ".local/share/thor/thor") ...$args }
$env.config.show_banner = false
$env.config.hooks.command_not_found = {|name| ^($env.HOME | path join ".local/share/thor/thor") react notfound $name; null }
if ($env.THOR_BANNER? | default "1") != "0" and (is-terminal --stdout) { thor banner }
