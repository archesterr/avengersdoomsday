
const NAME = 'character-motion';
let serial = 0;

// GNOME builds a shader once per class, so every effect gets a class of its own: that is how a new character's effect gets in without a new login.
function makeEffect(code) {
    const [, declarations, main] = /^([\s\S]*)void main\(\) *\{([\s\S]*)\}\s*$/.exec(code);
    const uniforms = ['uOpen', 'uProgress', 'uSize', 'uPadding', 'uSeed', 'uTime'];
    const own = {
        play(actor, open, ms, done) {
            const frame = actor.meta_window.get_frame_rect();
            this._at ??= Object.fromEntries(uniforms.map(u => [u, this.get_uniform_location(u)]));
            this._ms = ms; this._k = 0;
            this._put('uOpen', open ? 1 : 0); this._put('uPadding', Math.max(0, (actor.width - frame.width) / 2)); this._put('uSeed', Math.random());
            this.set_uniform_float(this._at.uSize, 2, [actor.width, actor.height]);
            const t = this._line = new Clutter.Timeline({duration: ms});
            t.set_actor?.(actor);
            t.connect('new-frame', () => { this._k = t.get_progress(); this.queue_repaint(); });
            t.connect('stopped', () => { this._line = null; done(); });
            t.start();
        },
        finish() { this._line?.stop(); },
        _put(u, v) { this.set_uniform_float(this._at[u], 1, [v]); },
        _before() {
            if (STRAIGHT_ALPHA) this.get_pipeline().set_blend('RGB = ADD (SRC_COLOR * (SRC_COLOR[A]), DST_COLOR * (1-SRC_COLOR[A])) A = ADD (SRC_COLOR, DST_COLOR * (1-SRC_COLOR[A]))');
            if (this._at) { this._put('uProgress', this._k); this._put('uTime', this._k * this._ms / 1000); }
        },
    };
    let Effect;
    if (Shell.GLSLEffect) {
        Effect = class extends Shell.GLSLEffect {
            vfunc_build_pipeline() { this.add_glsl_snippet((Shell.SnippetHook ?? Cogl.SnippetHook).FRAGMENT, declarations, main, true); }
            vfunc_paint_target(...a) { this._before(); super.vfunc_paint_target(...a); }
        };
    } else {
        Effect = class extends Clutter.ShaderEffect {
            vfunc_get_static_snippet() { const s = Cogl.Snippet.new(Cogl.SnippetHook.FRAGMENT, declarations, null); s.set_replace(main); return s; }
            vfunc_paint_target(...a) { this._before(); super.vfunc_paint_target(...a); }
        };
    }
    Object.assign(Effect.prototype, own);
    return GObject.registerClass({GTypeName: `CharacterMotion${Date.now()}n${serial++}`}, Effect);
}

class Motion {
    constructor(dir) {
        this._dir = dir;
        this._running = new Set();
        this._load();
        // another character brings another effect.frag. Switching the extension off and on instead would write settings right after the
        // wallpaper changed, and that can freeze GNOME 46 (its clean-up and its settings thread then wait for each other)
        this._watch = Gio.File.new_for_path(`${dir}/effect.frag`).monitor(Gio.FileMonitorFlags.NONE, null);
        this._watch.connect('changed', (_m, _f, _o, what) => {
            if (what !== Gio.FileMonitorEvent.CHANGES_DONE_HINT) return;
            try { this._load(); } catch (e) { logError(e, 'Character Motion keeps its last effect'); }
        });
        this._desktop = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        const self = this, wm = Main.wm;
        this._orig = wm._shouldAnimateActor;
        const from = () => { const s = new Error().stack; return s.includes('_mapWindow@') ? 'open' : s.includes('_destroyWindow@') ? 'close' : null; };
        // GNOME asks "should this window be animated?" and then calls actor.ease(): that one call becomes our effect
        wm._shouldAnimateActor = function (actor, types) {
            const what = from();
            if (what && self._wanted(actor, what)) {
                const ease = actor.ease;
                actor.ease = function (...a) {
                    if (!from()) return ease.apply(this, a);
                    actor.ease = ease;
                    return self._play(actor, what === 'open');
                };
                return true;
            }
            return self._orig.apply(this, [actor, types]);
        };
        this._kill = global.window_manager.connect('kill-window-effects', (_wm, actor) => actor.get_effect(NAME)?.finish());
    }

    _load() {
        const read = n => new TextDecoder().decode(GLib.file_get_contents(`${this._dir}/${n}`)[1]);
        const code = read('effect.frag');
        this._Effect = makeEffect(read('common.glsl') + code);
        this._ms = parseInt(/duration: *(\d+)/.exec(code)?.[1] ?? 700);
        this._spare = [];
    }

    _wanted(actor, what) {
        const T = Meta.WindowType;
        // your own setting decides; GNOME's St.Settings also says no on every machine without a graphics chip
        return this._desktop.get_boolean('enable-animations') && [T.NORMAL, T.DIALOG, T.MODAL_DIALOG].includes(actor.meta_window.window_type) && !(what === 'close' && Main.overview.visible);
    }

    _play(actor, open) {
        actor.get_effect(NAME)?.finish();
        actor.set_pivot_point(0.5, 0.5);
        actor.opacity = 255; actor.scale_x = actor.scale_y = 1;
        const fx = this._spare.pop() ?? new this._Effect();
        const direct = Meta.disable_unredirect_for_display;      // GNOME 47 and older
        actor.add_effect_with_name(NAME, fx);
        this._running.add(fx);
        direct ? Meta.disable_unredirect_for_display(global.display) : global.compositor.disable_unredirect();
        global.begin_work();
        fx.play(actor, open, this._ms, () => {
            direct ? Meta.enable_unredirect_for_display(global.display) : global.compositor.enable_unredirect();
            global.end_work();
            this._running.delete(fx);
            actor.remove_effect(fx);
            if (this._spare.length < 4 && fx instanceof this._Effect) this._spare.push(fx);
            open ? Main.wm._mapWindowDone(global.window_manager, actor) : Main.wm._destroyWindowDone(global.window_manager, actor);
        });
    }

    destroy() {
        Main.wm._shouldAnimateActor = this._orig;
        this._watch.cancel();
        global.window_manager.disconnect(this._kill);
        [...this._running].forEach(fx => fx.finish());
        this._spare = [];
    }
}
