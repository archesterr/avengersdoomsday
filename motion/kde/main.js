// SPDX-License-Identifier: GPL-3.0-or-later      follows the KWin script of Burn My Windows
"use strict";
const skip = ["ksmserver ksmserver", "ksmserver-logout-greeter ksmserver-logout-greeter", "ksplashqml ksplashqml", "spectacle org.kde.spectacle"];

class CharacterMotion {
    constructor() {
        effect.animationEnded.connect(w => this.force(w, null));
        effects.windowAdded.connect(w => this.run(w, true));
        effects.windowClosed.connect(w => this.run(w, false));
        effects.windowDataChanged.connect((w, role) => {
            const key = role == Effect.WindowAddedGrabRole ? "motionIn" : role == Effect.WindowClosedGrabRole ? "motionOut" : null;
            if (key && w[key] && effect.isGrabbed(w, role)) { cancel(w[key]); delete w[key]; this.force(w, null); }
        });
        this.shader = effect.addFragmentShader(Effect.MapTexture, "effect.frag");
    }
    force(w, on) { w.setData(Effect.WindowForceBackgroundContrastRole, on); w.setData(Effect.WindowForceBlurRole, on); }
    wanted(w) {
        if (/^plasmashell /.test(w.windowClass)) return w.hasDecoration;
        if (skip.indexOf(w.windowClass) != -1 || (!w.hasDecoration && w.onAllDesktops)) return false;
        return w.hasDecoration || (!w.popupWindow && !w.lockScreen && !w.outline && w.managed && (w.normalWindow || w.dialog));
    }
    run(w, open) {
        if (effects.hasActiveFullScreenEffect || !this.wanted(w) || !w.visible || (!open && w.skipsCloseAnimation) || effect.isGrabbed(w, open ? Effect.WindowAddedGrabRole : Effect.WindowClosedGrabRole)) return;
        if (!open && w.motionIn) { cancel(w.motionIn); delete w.motionIn; }
        this.force(w, true);
        effect.setUniform(this.shader, "uOpen", open ? 1.0 : 0.0);
        effect.setUniform(this.shader, "uSeed", Math.random());
        w[open ? "motionIn" : "motionOut"] = animate({window: w, curve: QEasingCurve.Linear, duration: animationTime(@MS@),
            animations: [{type: Effect.ShaderUniform, fragmentShader: this.shader, uniform: "uProgress", from: 0.0, to: 1.0}]});
    }
}
new CharacterMotion();
