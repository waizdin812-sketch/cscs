"""UE Python, an empty destination in a staging project with the original CSCS texture sets."""
import unreal as u

lib = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
me = u.MaterialEditingLibrary
prop = u.MaterialProperty
dest = '/Game/Cape/Lanwan/GloveActions'


def attrs(obj, **values):
    for key, value in values.items():
        obj.set_editor_property(key, value)
    return obj


def create(style, path):
    label = 'M_Grip_' + style
    # Never modify the source materials or the source textures.
    assert not lib.does_asset_exist(dest + '/' + label)
    mat = tools.create_asset(label, dest, u.Material, u.MaterialFactoryNew())
    attrs(mat, used_with_skeletal_mesh=True, two_sided=True)

    def node(kind, x, y, **params):
        cls = getattr(u, 'MaterialExpression' + kind)
        return attrs(me.create_material_expression(mat, cls, x, y), **params)

    def wire(source, target, key):
        op, pin = source if isinstance(source, tuple) else (source, '')
        assert me.connect_material_expressions(op, pin, target, key), key

    def out(source, key):
        op, pin = source if isinstance(source, tuple) else (source, '')
        assert me.connect_material_property(op, pin, getattr(prop, 'MP_' + key)), key

    def scalar(x, y, v):
        return node('Constant', x, y, r=v)

    def rgb(x, y, r, g, b):
        return node('Constant3Vector', x, y, constant=u.LinearColor(r, g, b, 1.))

    def binary(kind, x, y, a, b):
        op = node(kind, x, y)
        wire(a, op, 'A')
        wire(b, op, 'B')
        return op

    def unary(kind, x, y, value):
        op = node(kind, x, y)
        wire(value, op, '')
        return op

    def lerp(x, y, a, b, t):
        op = binary('LinearInterpolate', x, y, a, b)
        wire(t, op, 'Alpha')
        return op

    def texture(y, suffix, sampler):
        t = lib.load_asset(path + '_' + suffix)
        assert t, path
        return node('TextureSample', -2020, y, texture=t,
                    sampler_type=getattr(u.MaterialSamplerType, 'SAMPLERTYPE_' + sampler))

    c = texture(-550, 'C', 'COLOR')
    n = texture(420, 'N', 'NORMAL')
    rough = texture(930, 'R', 'MASKS')
    cloth = (c, 'RGB')
    if style == 'Bare':
        skin = scalar(-1480, -510, 1.)
        normal = (n, 'RGB')
    else:
        # RGB stores a unit smooth normal in the original vertex tangent
        # frame. Apply just the XY relief of the original weave over it.
        attr = node('VertexColor', -1880, 180)
        twice = binary('Multiply', -1560, 250, attr, scalar(-1810, 360, 2.))
        soft = binary('Subtract', -1310, 250, twice, scalar(-1490, 374, 1.))
        relief = binary('Multiply', -1350, 545, (n, 'RGB'), rgb(-1670, 680, .44, .44, .02))
        normal = unary('Normalize', -690, 382, binary('Add', -990, 384, soft, relief))
        # The wrist band and the glove fabric retain the original colour.
        chroma = binary('Subtract', -1660, -555, (c, 'R'), (c, 'B'))
        warm = binary('Multiply', -1410, -501, chroma, scalar(-1570, -380, 11.))
        warm = unary('Saturate', -1210, -501, warm)
        light = unary('Saturate', -1260, -295, binary('Multiply', -1530, -252,
                      (c, 'G'), scalar(-1790, -155, 8.)))
        skin = binary('Multiply', -1000, -404, warm, light)
        if style == 'Ember':
            skin = binary('Multiply', -825, -402, skin, (attr, 'A'))
    gain = lerp(-710, -850, rgb(-1000, -950, 1.02, 1.02, 1.02),
                rgb(-1000, -810, 1.21, 1.036, .919), skin)
    out(binary('Multiply', -330, -650, cloth, gain), 'BASE_COLOR')
    # Keep the shadow side of fingers readable at the current exposure.
    bounce = lerp(-650, -110, rgb(-970, -202, .027, .027, .028),
                  rgb(-970, -64, .116, .079, .062), skin)
    lit = binary('Multiply', -405, -125, cloth, bounce)
    out(unary('EyeAdaptationInverse', -218, -113, lit), 'EMISSIVE_COLOR')
    out(normal, 'NORMAL')
    out((rough, 'R'), 'ROUGHNESS')
    out(scalar(-370, 945, .224), 'SPECULAR')
    me.recompile_material(mat)
    assert lib.save_loaded_asset(mat, False)
    u.log('ART179 finish ' + label + ' ' + path)


for kind, source in [('Male', '/Game/Coast/H_c15ec111692720dccb'),
                     ('Grey', '/Game/Coast/H_70c6f22ebaf4b92530'),
                     ('Ember', '/Game/Cape/Ember_70c6f22ebaf4b92530'),
                     ('Bare', '/Game/CSCS/BareHands/Skin')]:
    create(kind, source)
u.log('ART179 done')
