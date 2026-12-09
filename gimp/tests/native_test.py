"""Run inside GIMP's python-fu-eval with the plugin registered; see README."""
import json
import os
from pathlib import Path
import sys
import gi

gi.require_version('Gimp','3.0')
gi.require_version('Gegl','0.4')
from gi.repository import Gimp, Gegl, Gio

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'plug-ins/lazily-color-adjust'))
from lca_core import load_profile, make_lut, transform_rgba_u8

WORK = Path(os.environ['LCA_TEST_WORK'])
PHOTO = Path(os.environ['LCA_TEST_PHOTO'])
PROFILE = Path(os.environ['LCA_TEST_PROFILE'])
FMT = "R'G'B'A u8"
results=[]


def check(label, condition):
    assert condition, label
    results.append(label)
    print('LCA_PASS',label,flush=True)


def run(name,image,profile=None):
    proc = Gimp.get_pdb().lookup_procedure(name)
    assert proc is not None,name
    config = proc.create_config()
    config.set_property('run-mode',Gimp.RunMode.NONINTERACTIVE)
    config.set_property('image',image)
    config.set_core_object_array('drawables',image.get_selected_layers())
    if profile is not None:
        config.set_property('profile-file',Gio.File.new_for_path(str(profile)))
    outcome=proc.run(config)
    return outcome


def successful(outcome):
    if outcome.index(0) != Gimp.PDBStatusType.SUCCESS:
        raise AssertionError('Plugin failed: '+str(outcome.index(1)))


def pixels(layer):
    rect=Gegl.Rectangle.new(0,0,layer.get_width(),layer.get_height())
    return bytes(layer.get_buffer().get(rect,1.0,FMT,Gegl.AbyssPolicy.NONE))


def main():
    print('LCA_NATIVE_GIMP',Gimp.version(),flush=True)
    check('plugin and comparison procedures registered',all(Gimp.get_pdb().lookup_procedure(n) is not None
          for n in ['plug-in-lazily-color-adjust','plug-in-lazily-color-adjust-compare']))
    import importlib.util
    gi.require_version('GimpUi','3.0')
    gi.require_version('Gtk','3.0')
    from gi.repository import GimpUi, Gtk, GLib
    spec=importlib.util.spec_from_file_location('lca_plugin',ROOT/'plug-ins/lazily-color-adjust/lazily-color-adjust.py')
    plugin=importlib.util.module_from_spec(spec);spec.loader.exec_module(plugin)
    GimpUi.init('lca-native-test')
    procedure=Gimp.get_pdb().lookup_procedure('plug-in-lazily-color-adjust')
    dialog_config=procedure.create_config()
    dialog_config.set_property('profile-file',Gio.File.new_for_path(str(PROFILE)))
    def respond(response):
        for window in Gtk.Window.list_toplevels():
            if isinstance(window,GimpUi.ProcedureDialog):
                window.response(response)
        return False
    GLib.timeout_add(300,respond,Gtk.ResponseType.CANCEL)
    check('native JSON chooser cancellation',plugin.choose_profile(procedure,dialog_config) is False)
    GLib.timeout_add(300,respond,Gtk.ResponseType.OK)
    check('native JSON chooser acceptance',plugin.choose_profile(procedure,dialog_config) is True)
    language=os.environ.get('LCA_TEST_LANGUAGE','en')
    label=procedure.get_menu_label()
    check('native menu localized: '+language,('印刷用補正' in label) if language=='ja' else ('Print Correction' in label and '印刷' not in label))
    image=Gimp.Image.new(3,2,Gimp.ImageBaseType.RGB)
    image.set_color_profile(Gimp.ColorProfile.new_rgb_srgb())
    layer=Gimp.Layer.new(image,'Original',3,2,Gimp.ImageType.RGBA_IMAGE,100,Gimp.LayerMode.NORMAL)
    image.insert_layer(layer,None,0)
    data=bytes([255,102,102,255, 102,102,102,128, 255,255,102,32,
                0,0,255,0, 102,255,255,200, 255,255,255,255])
    rect=Gegl.Rectangle.new(0,0,3,2)
    layer.get_buffer().set(rect,FMT,data)
    layer.get_buffer().flush()
    layer.update(0,0,3,2)
    original=pixels(layer)
    snapshot=Gimp.Layer.new_from_visible(image,image,'expected projection')
    projection=pixels(snapshot)
    snapshot.delete()
    successful(run('plug-in-lazily-color-adjust',image,PROFILE))
    output=image.get_layers()[0]
    check('corrected layer name localized',output.get_name().startswith('LCA 補正後' if language=='ja' else 'LCA Corrected'))
    transformed=pixels(output)
    expected=transform_rgba_u8(projection,make_lut(load_profile(PROFILE)))
    check('native output matches pure pixel transform exactly',transformed==expected)
    check('alpha preserved byte-for-byte',transformed[3::4]==projection[3::4])
    check('original pixels preserved',pixels(layer)==original)
    check('only one corrected layer added',len(image.get_layers())==2)
    check('source hidden and corrected result visible',not layer.get_visible() and output.get_visible())
    successful(run('plug-in-lazily-color-adjust-compare',image))
    check('compare restores original visibility',layer.get_visible() and not output.get_visible())
    successful(run('plug-in-lazily-color-adjust-compare',image))
    check('compare restores corrected visibility',not layer.get_visible() and output.get_visible())
    outcome=run('plug-in-lazily-color-adjust',image,PROFILE)
    check('double correction rejected without adding layers',outcome.index(0)==Gimp.PDBStatusType.EXECUTION_ERROR and len(image.get_layers())==2)
    # Changes to layer membership must not let comparison hide unrelated layers.
    extra=Gimp.Layer.new(image,'Later layer',3,2,Gimp.ImageType.RGBA_IMAGE,100,Gimp.LayerMode.NORMAL)
    image.insert_layer(extra,None,0)
    outcome=run('plug-in-lazily-color-adjust-compare',image)
    check('comparison rejects changed layer structure',outcome.index(0)==Gimp.PDBStatusType.EXECUTION_ERROR and extra.get_visible())
    image.delete()

    photo=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,Gio.File.new_for_path(str(PHOTO)))
    size=(photo.get_width(),photo.get_height())
    precision=photo.get_precision()
    resolution=photo.get_resolution()
    color_profile=photo.get_effective_color_profile()
    old_layers=photo.get_layers()
    old_pixels=[pixels(x) for x in old_layers]
    successful(run('plug-in-lazily-color-adjust',photo,PROFILE))
    output=photo.get_layers()[0]
    check('real photo dimensions unchanged',(photo.get_width(),photo.get_height())==size)
    check('real photo precision unchanged',photo.get_precision()==precision)
    check('real photo resolution unchanged',photo.get_resolution()==resolution)
    check('real photo profile unchanged',photo.get_effective_color_profile().is_equal(color_profile))
    check('real photo original pixel data unchanged',all(pixels(layer)==raw for layer,raw in zip(old_layers,old_pixels)))
    data=pixels(output)
    (WORK/'native-after.rgba').write_bytes(data)
    (WORK/'native-after-size.json').write_text(json.dumps(size))
    successful(run('plug-in-lazily-color-adjust-compare',photo))
    successful(run('plug-in-lazily-color-adjust-compare',photo))
    # Save a layered project to verify persistent comparison state in XCF.
    check('layered XCF save',Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,photo,Gio.File.new_for_path(str(WORK/'native-result.xcf'))))
    photo.delete()
    reopened=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,Gio.File.new_for_path(str(WORK/'native-result.xcf')))
    successful(run('plug-in-lazily-color-adjust-compare',reopened))
    check('comparison works after XCF reopen',not reopened.get_layers()[0].get_visible())
    reopened.delete()
    # Invalid JSON must leave the image unchanged.
    invalid=WORK/'invalid.json';invalid.write_text('{')
    fresh=Gimp.Image.new(1,1,Gimp.ImageBaseType.RGB)
    base=Gimp.Layer.new(fresh,'Original',1,1,Gimp.ImageType.RGBA_IMAGE,100,Gimp.LayerMode.NORMAL)
    fresh.insert_layer(base,None,0)
    outcome=run('plug-in-lazily-color-adjust',fresh,invalid)
    check('invalid JSON rejected with original intact',outcome.index(0)==Gimp.PDBStatusType.EXECUTION_ERROR and fresh.get_layers()==[base] and base.get_visible())
    error=str(outcome.index(1))
    check('native error localized',('JSONを読み取れません' in error) if language=='ja' else ('Could not read the JSON' in error))
    fresh.convert_precision(Gimp.Precision.U16_NON_LINEAR)
    outcome=run('plug-in-lazily-color-adjust',fresh,PROFILE)
    check('unsupported precision rejected without conversion',outcome.index(0)==Gimp.PDBStatusType.EXECUTION_ERROR and fresh.get_precision()==Gimp.Precision.U16_NON_LINEAR and len(fresh.get_layers())==1)
    fresh.delete()
    (WORK/'native-results.json').write_text(json.dumps({'gimp':Gimp.version(),'passed':results},ensure_ascii=False,indent=2))
    print('LCA_NATIVE_ALL_PASS',len(results),flush=True)

main()
