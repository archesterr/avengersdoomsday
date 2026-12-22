// SPDX-License-Identifier: GPL-3.0-or-later
const {Clutter, Cogl, Gio, GLib, GObject, Meta, Shell} = imports.gi;
const Main = imports.ui.main;
const Me = imports.misc.extensionUtils.getCurrentExtension();

const STRAIGHT_ALPHA = parseFloat(imports.misc.config.PACKAGE_VERSION) >= 44.2;
class CharacterMotion {
    enable() { this._motion = new Motion(Me.path); }
    disable() { this._motion.destroy(); this._motion = null; }
}
function init() { return new CharacterMotion(); }
