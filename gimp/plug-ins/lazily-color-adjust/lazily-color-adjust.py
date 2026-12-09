#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""LazilyColorAdjust 0.1.0 for GIMP 3; local files and native GIMP APIs only."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lca_core import load_profile, make_lut, transform_rgba_u8
import gi

gi.require_version('Gimp', '3.0')
gi.require_version('Gegl', '0.4')
from gi.repository import Gimp, Gegl, GObject, GLib

APPLY = 'plug-in-lazily-color-adjust'
COMPARE = 'plug-in-lazily-color-adjust-compare'
TAG = 'lazily-color-adjust-result-v1'
FORMAT = "R'G'B'A u8"


def _tagged_layers(image):
    return [layer for layer in image.get_layers() if layer.get_parasite(TAG) is not None]


def validate_image(image):
    if image.get_base_type() != Gimp.ImageBaseType.RGB:
        raise ValueError('RGB画像を開いてください。グレースケール・インデックス画像は未対応です。')
    if image.get_precision() not in (Gimp.Precision.U8_NON_LINEAR, Gimp.Precision.U8_PERCEPTUAL):
        raise ValueError('初版は8bit・非線形のRGB画像に対応しています。画像の複製で精度を変換してお試しください。')
    profile = image.get_effective_color_profile()
    if profile is None or not profile.is_equal(Gimp.ColorProfile.new_rgb_srgb()):
        raise ValueError('画像をGIMP内蔵のsRGBへ「変換」してから実行してください。プロファイルの割り当てだけでは色が変わります。')
    if image.get_floating_sel() is not None:
        raise ValueError('フローティング選択範囲を確定してから実行してください。')
    if _tagged_layers(image):
        raise ValueError('この画像には補正結果があります。「補正前後を切り替える」で比較できます。やり直す場合は補正を取り消してください。')
    if not any(layer.get_visible() for layer in image.get_layers()):
        raise ValueError('表示されているレイヤーがありません。')


def apply_to_image(image, filename):
    profile = load_profile(filename)  # Validate before touching the image.
    validate_image(image)
    lut = make_lut(profile)
    originals = list(image.get_layers())
    states = [(layer, layer.get_visible()) for layer in originals]
    output, inserted = None, False
    old_selection = list(image.get_selected_layers())
    if not image.undo_group_start():
        raise RuntimeError('取り消し用の履歴を開始できません。')
    try:
        name = 'LCA 補正後 — ' + (profile.printer or Path(filename).stem)
        output = Gimp.Layer.new_from_visible(image, image, name)
        if output is None:
            raise RuntimeError('表示画像のコピーを作れませんでした。')
        output.set_offsets(0, 0)
        output.set_mode(Gimp.LayerMode.NORMAL)
        output.set_opacity(100)
        output.set_visible(True)
        # Process an unattached snapshot. Original layers are never written to.
        buffer = output.get_buffer()
        width, height = output.get_width(), output.get_height()
        if (width, height) != (image.get_width(), image.get_height()):
            raise RuntimeError('表示画像のサイズが一致しないため中止しました。')
        Gimp.progress_init('印刷用の色を補正しています…')
        rows = max(1, min(32, 65536 // max(width, 1)))
        for y in range(0, height, rows):
            rect = Gegl.Rectangle.new(0, y, width, min(rows, height-y))
            raw = buffer.get(rect, 1.0, FORMAT, Gegl.AbyssPolicy.NONE)
            buffer.set(rect, FORMAT, transform_rgba_u8(raw, lut))
            Gimp.progress_update((y + rect.height) / height)
        buffer.flush()
        output.update(0, 0, width, height)
        info = {'version': 1, 'showingAfter': True,
                'originals': [{'tattoo': layer.get_tattoo(), 'visible': visible}
                              for layer, visible in states]}
        output.attach_parasite(Gimp.Parasite.new(TAG, 1, json.dumps(info).encode('utf-8')))
        if not image.insert_layer(output, None, 0):
            raise RuntimeError('補正レイヤーを追加できませんでした。')
        inserted = True
        for layer, _ in states:
            layer.set_visible(False)
        image.set_selected_layers([output])
        return output
    except Exception:
        if inserted:
            image.remove_layer(output)
        elif output is not None:
            output.delete()
        for layer, visible in states:
            layer.set_visible(visible)
        if old_selection:
            image.set_selected_layers(old_selection)
        raise
    finally:
        image.undo_group_end()
        Gimp.displays_flush()


def toggle_comparison(image):
    matches = _tagged_layers(image)
    if len(matches) != 1:
        raise ValueError('この画像で一度「LazilyColorAdjust 印刷用補正」を実行してください。')
    output = matches[0]
    try:
        raw = bytes(output.get_parasite(TAG).get_data())
        if len(raw) > 100000:
            raise ValueError()
        state = json.loads(raw.decode('utf-8'))
        if state.get('version') != 1 or not isinstance(state.get('originals'), list):
            raise ValueError()
        current = {layer.get_tattoo(): layer for layer in image.get_layers() if layer != output}
        stored = state['originals']
        if len(stored) != len(current) or any(type(x.get('tattoo')) is not int or type(x.get('visible')) is not bool for x in stored):
            raise ValueError()
        if {x['tattoo'] for x in stored} != set(current):
            raise ValueError()
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        raise ValueError('補正後にレイヤー構成が変わっています。目のアイコンで手動比較するか、補正を取り消してください。') from exc
    # Actual visibility, rather than saved UI state, also respects manual eye toggles.
    show_after = not output.get_visible()
    image.undo_group_start()
    try:
        for x in stored:
            current[x['tattoo']].set_visible(False if show_after else x['visible'])
        output.set_visible(show_after)
        state['showingAfter'] = show_after
        output.attach_parasite(Gimp.Parasite.new(TAG, 1, json.dumps(state).encode('utf-8')))
        if show_after:
            image.set_selected_layers([output])
    finally:
        image.undo_group_end()
        Gimp.displays_flush()


def choose_profile(procedure, config):
    gi.require_version('GimpUi', '3.0')
    gi.require_version('Gtk', '3.0')
    from gi.repository import GimpUi, Gtk
    GimpUi.init('lazily-color-adjust')
    dialog = GimpUi.ProcedureDialog.new(procedure, config, 'LazilyColorAdjust — 印刷用補正')
    GimpUi.window_set_transient(dialog)
    label = Gtk.Label(label='保存したJSONを選んでください。\n表示中の画像全体を補正します。元のレイヤーは残ります。\n補正後は「色 → LazilyColorAdjust 補正前後を切り替える」で比較できます。')
    label.set_line_wrap(True)
    label.set_xalign(0)
    label.set_margin_start(12)
    label.set_margin_end(12)
    label.set_margin_top(12)
    label.set_margin_bottom(12)
    dialog.get_content_area().pack_start(label, False, False, 0)
    label.show()
    dialog.fill(['profile-file'])
    try:
        accepted = dialog.run()
    finally:
        dialog.destroy()
    return accepted


class LazilyColorAdjust(Gimp.PlugIn):
    def do_set_i18n(self, name):
        return False, None, None

    def do_query_procedures(self):
        return [APPLY, COMPARE]

    def do_create_procedure(self, name):
        if name not in (APPLY, COMPARE):
            return None
        procedure = Gimp.ImageProcedure.new(self, name, Gimp.PDBProcType.PLUGIN, self.run, None)
        procedure.set_image_types('RGB*')
        procedure.set_sensitivity_mask(Gimp.ProcedureSensitivityMask.DRAWABLE)
        procedure.set_menu_label('LazilyColorAdjust 印刷用補正…' if name == APPLY else 'LazilyColorAdjust 補正前後を切り替える')
        procedure.add_menu_path('<Image>/Colors')
        procedure.set_attribution('LazilyColorAdjust', 'LazilyColorAdjust', '2026')
        procedure.set_documentation(
            '目視測定のJSONから印刷用の色を補正します。',
            '表示中の画像全体を新しいレイヤーへ補正し、元のレイヤーは保持します。'
            '選択範囲に関係なく全体が対象です。8bit sRGB画像用の試作補正です。', None)
        if name == APPLY:
            procedure.add_file_argument('profile-file', '保存した補正JSON',
                                        '7色すべて測定したLazilyColorAdjustのJSONを選びます。',
                                        Gimp.FileChooserAction.OPEN, False, None,
                                        GObject.ParamFlags.READWRITE)
        return procedure

    def run(self, procedure, run_mode, image, drawables, config, data):
        Gegl.init(None)
        try:
            if procedure.get_name() == COMPARE:
                toggle_comparison(image)
            else:
                if run_mode == Gimp.RunMode.INTERACTIVE:
                    accepted = choose_profile(procedure, config)
                    if not accepted:
                        return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, None)
                selected = config.get_property('profile-file')
                if selected is None or selected.get_path() is None:
                    raise ValueError('パソコンに保存した補正JSONを選んでください。')
                apply_to_image(image, selected.get_path())
            return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, None)
        except Exception as exc:
            return procedure.new_return_values(Gimp.PDBStatusType.EXECUTION_ERROR, GLib.Error(str(exc)))


if __name__ == '__main__':
    Gimp.main(LazilyColorAdjust.__gtype__, sys.argv)
