"""Run with python tests/compatibility.py <blender executable> <CATS ZIP>."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
from types import SimpleNamespace
import zipfile


def run_package(blender, package):
    # Keep paths short on Windows and isolate preferences, settings and assets.
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as profile:
        with zipfile.ZipFile(package) as archive:
            manifest = tomllib.loads(archive.read('blender_manifest.toml').decode())
            assert 'blender_version_max' not in manifest
            archive.extractall(Path(profile) / 'extensions' / 'user_default' / manifest['id'])
        subprocess.run(
            [blender, '-b', '--factory-startup', '--offline-mode', '--python-exit-code', '1',
             '--python', str(Path(__file__).resolve()), '--', 'test-extension'],
            env=dict(os.environ, BLENDER_USER_RESOURCES=profile),
            check=True,
        )


def test_probe(cats, bpy):
    app = SimpleNamespace(version=(99, 0, 0), version_string='99.0.0', timers=bpy.app.timers)
    api = SimpleNamespace(app=app, props=bpy.props, types=bpy.types, utils=bpy.utils)
    cats.check_blender_compatibility(api)
    app.timers = SimpleNamespace(register=None)
    try:
        cats.check_blender_compatibility(api)
    except ImportError as error:
        assert 'bpy.app.timers.register' in str(error)
        assert 'bpy.app.timers.unregister' in str(error)
    else:
        raise AssertionError('Missing timer APIs should prevent registration')

    releases = [
        dict(tag_name='5.2.1.0', zipball_url='old'),
        dict(tag_name='v5.3.0.0', zipball_url='shared'),
        dict(tag_name='5.4.0.0', zipball_url='new'),
        dict(tag_name='5.5.0.0', zipball_url='preview', prerelease=True),
    ]
    assert list(cats.updater._build_version_list(releases)) == ['5.4.0.0', '5.3.0.0']


def test_avatar(bpy):
    bpy.ops.object.armature_add()
    rig = bpy.context.object
    bpy.context.scene.armature = rig.name
    bpy.ops.mesh.primitive_cube_add()
    body = bpy.context.object
    body.parent = rig
    basis = body.shape_key_add(name='Basis')
    key = body.shape_key_add(name='Test')
    key.data[0].co.x += 0.5
    expected = key.data[0].co.x
    body.active_shape_key_index = 1
    assert bpy.ops.cats_shapekey.shape_key_to_basis() == {'FINISHED'}
    assert basis.data[0].co.x == expected

    path = str(Path(os.environ['BLENDER_USER_RESOURCES']) / 'avatar.fbx')
    assert bpy.ops.cats_importer.export_fbx(filepath=path) == {'FINISHED'}
    assert bpy.context.object == body
    before = set(bpy.data.objects)
    assert bpy.ops.cats_importer.import_any_model(filepath=path) == {'FINISHED'}
    imported = set(bpy.data.objects) - before
    assert sorted(obj.type for obj in imported) == ['ARMATURE', 'MESH']


def test_extension():
    import addon_utils
    import bpy

    name = 'bl_ext.user_default.cats_blender_plugin'
    for cycle in range(2):
        cats = addon_utils.enable(name)
        assert cats is not None
        classes = cats.tools.register.__bl_ordered_classes
        assert classes and all(cls.is_registered for cls in classes)
        assert bpy.app.timers.is_registered(cats.tools.settings.apply_settings_with_timeout)
        if cycle == 0:
            test_probe(cats, bpy)
            test_avatar(bpy)
        addon_utils.disable(name)
        assert not bpy.app.timers.is_registered(cats.tools.settings.apply_settings_with_timeout)
        assert not hasattr(bpy.types.Scene, 'cats_updater_version_list')
    print(f'CATS passed on Blender {bpy.app.version_string} ({len(classes)} classes)')


if __name__ == '__main__':
    if sys.argv[-2:] == ['--', 'test-extension']:
        test_extension()
    else:
        run_package(*sys.argv[1:])
