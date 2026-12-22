# Rogers for Nushell. Installed as ~/.local/share/nushell/vendor/autoload/rogers.nu
def --wrapped rogers [...args] { ^($env.HOME | path join ".local/share/rogers/rogers") ...$args }
def --wrapped steve [...args] { ^($env.HOME | path join ".local/share/rogers/rogers") ...$args }
$env.config.show_banner = false
$env.config.hooks.command_not_found = {|name| ^($env.HOME | path join ".local/share/rogers/rogers") react notfound $name; null }
if ($env.ROGERS_BANNER? | default "1") != "0" and (is-terminal --stdout) { rogers banner }
